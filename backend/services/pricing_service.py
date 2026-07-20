"""Pricing engine: расчёт цен по формулам контрактов и sensitivity-анализ.

Поддерживает три типа формул:
- fixed: фиксированная цена на весь срок контракта
- floating: плавающая цена, привязанная к внешним индексам (котировки, CPI, FX)
- hybrid: комбинация фиксированной и плавающей частей

Каждая формула содержит компоненты:
- base_price: базовая цена
- indexation: индексация по внешним индексам
- premium/discount: премия/скидка к базе
- volume_discount: скидка за объём
- logistics: стоимость логистики
- penalty: штраф за просрочку
"""
import sqlite3
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

from .db import get_connection, get_conn


# ── Dataclasses ──────────────────────────────────────────────────────────────

@dataclass
class FormulaComponent:
    """Один компонент формулы цены."""
    name: str
    value: float
    unit: str = ""  # RUB, USD, %, days
    description: str = ""


@dataclass
class PricingFormula:
    """Полная формула цены контракта."""
    formula_id: str
    contract_id: str
    supplier_id: str
    formula_type: str  # fixed / floating / hybrid
    base_price: FormulaComponent
    indexation: Optional[FormulaComponent] = None
    premium_discount: Optional[FormulaComponent] = None
    volume_discount_threshold: Optional[float] = None
    volume_discount_pct: Optional[float] = None
    logistics_cost_per_ton: Optional[float] = None
    logistics_included: bool = False
    penalty_per_day_pct: Optional[float] = None
    currency: str = "RUB"
    valid_from: Optional[date] = None
    valid_to: Optional[date] = None
    notes: str = ""


@dataclass
class PriceCalculation:
    """Результат расчёта цены."""
    formula_id: str
    contract_id: str
    supplier_id: str
    base_price_ton: float
    indexation_adjustment: float
    premium_discount_amount: float
    volume_discount_amount: float
    logistics_cost_ton: float
    penalty_per_day: float
    final_price_ton: float
    currency: str
    volume_tons: float
    total_cost: float
    components: list[FormulaComponent] = field(default_factory=list)


@dataclass
class SensitivityResult:
    """Результат sensitivity-анализа."""
    parameter: str
    base_value: float
    delta_pct: float
    price_before: float
    price_after: float
    price_change: float
    price_change_pct: float


@dataclass
class BacktestResult:
    """Результат backtest'а формулы."""
    period: str
    formula_price_avg: float
    market_price_avg: float
    export_parity_avg: float = 0  # ponytail: добавлен экспортный паритет
    diff_rub: float = 0
    diff_pct: float = 0
    savings_if_fixed: float = 0
    currency: str = "RUB"


# ── Formula loading ──────────────────────────────────────────────────────────

def load_formulas(
    contract_id: str | None = None,
    supplier_id: str | None = None,
    active_only: bool = True,
    formula_id: str | None = None,
) -> list[PricingFormula]:
    """Загрузить формулы цен из БД."""
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    try:
        query = "SELECT * FROM contract_pricing_formulas WHERE 1=1"
        params: list = []
        if active_only:
            query += " AND is_active = 1"
        if contract_id:
            query += " AND contract_id = ?"
            params.append(contract_id)
        if supplier_id:
            query += " AND supplier_id = ?"
            params.append(supplier_id)
        if formula_id:
            query += " AND formula_id = ?"
            params.append(formula_id)

        rows = conn.execute(query, params).fetchall()
        formulas = []
        for row in rows:
            r = dict(row)
            formulas.append(PricingFormula(
                formula_id=r["formula_id"],
                contract_id=r["contract_id"],
                supplier_id=r["supplier_id"],
                formula_type=r["formula_type"],
                base_price=FormulaComponent(
                    name="base_price",
                    value=r["base_price_value"],
                    unit=r["currency"] or "RUB",
                    description=r.get("base_price_component", ""),
                ),
                indexation=FormulaComponent(
                    name="indexation",
                    value=0,
                    unit="%",
                    description=f'{r.get("indexation_method", "")} / {r.get("indexation_index", "")}',
                ) if r.get("indexation_method") else None,
                premium_discount=FormulaComponent(
                    name="premium_discount",
                    value=r.get("premium_or_discount") or r.get("premium_pct") or 0,
                    unit="%",
                    description="Премия/скидка",
                ),
                volume_discount_threshold=r.get("volume_discount_threshold_tons"),
                volume_discount_pct=r.get("volume_discount_pct"),
                logistics_cost_per_ton=r.get("logistics_cost_per_ton"),
                logistics_included=(r.get("logistics_included", "нет") == "да"),
                penalty_per_day_pct=r.get("penalty_per_day_pct"),
                currency=r.get("currency") or "RUB",
                valid_from=r.get("valid_from"),
                valid_to=r.get("valid_to"),
                notes=r.get("notes") or "",
            ))
        return formulas
    finally:
        conn.close()


# ── Price calculation ────────────────────────────────────────────────────────

def calculate_price(
    formula: PricingFormula,
    volume_tons: float,
    market_indices: dict | None = None,
) -> PriceCalculation:
    """Рассчитать цену по формуле контракта.

    Args:
        formula: формула ценообразования
        volume_tons: объём закупки в тоннах
        market_indices: текущие рыночные индексы {
            "usd_rub": float,        — курс доллара
            "cpi": float,            — индекс потребительских цен (база=100)
            "cpi_base": float,       — базовый CPI при подписании контракта
            "commodity_price": float, — цена сырья (LME, Platts и т.д.)
            "commodity_base": float,  — базовая цена сырья при подписании
            "lme_aluminum": float,    — цена алюминия LME
        }
    """
    if market_indices is None:
        market_indices = {}

    base = formula.base_price.value
    components: list[FormulaComponent] = []

    # 1. Базовая цена
    components.append(FormulaComponent(
        name="base_price", value=base, unit=formula.currency,
        description=formula.base_price.description,
    ))

    # 2. Индексация (для floating/hybrid формул)
    indexation_adj = 0.0
    if formula.indexation and formula.formula_type in ("floating", "hybrid"):
        indexation_adj = _calc_indexation(formula, market_indices)
        components.append(FormulaComponent(
            name="indexation", value=indexation_adj, unit=formula.currency,
            description=formula.indexation.description,
        ))

    # 3. Премия/скидка
    premium_amt = 0.0
    if formula.premium_discount:
        pct = formula.premium_discount.value
        premium_amt = base * pct / 100.0
        components.append(FormulaComponent(
            name="premium_discount", value=pct, unit="%",
            description=f"{'Премия' if pct >= 0 else 'Скидка'} {pct}%",
        ))

    # 4. Скидка за объём
    volume_disc_amt = 0.0
    if (formula.volume_discount_threshold and formula.volume_discount_pct
            and volume_tons >= formula.volume_discount_threshold):
        volume_disc_amt = (base + indexation_adj + premium_amt) * formula.volume_discount_pct / 100.0
        components.append(FormulaComponent(
            name="volume_discount", value=formula.volume_discount_pct, unit="%",
            description=f"Скидка за объём ≥{formula.volume_discount_threshold} т",
        ))

    # 5. Логистика
    logistics = 0.0
    if formula.logistics_cost_per_ton and not formula.logistics_included:
        logistics = formula.logistics_cost_per_ton
        components.append(FormulaComponent(
            name="logistics", value=logistics, unit=formula.currency,
            description="Стоимость доставки за тонну",
        ))

    # 6. Штраф за просрочку (за 1 день)
    penalty = 0.0
    if formula.penalty_per_day_pct:
        penalty = base * formula.penalty_per_day_pct / 100.0
        components.append(FormulaComponent(
            name="penalty_per_day", value=formula.penalty_per_day_pct, unit="%",
            description=f"Штраф {formula.penalty_per_day_pct}% в день",
        ))

    # Итоговая цена за тонну
    final_price = base + indexation_adj + premium_amt - volume_disc_amt + logistics

    return PriceCalculation(
        formula_id=formula.formula_id,
        contract_id=formula.contract_id,
        supplier_id=formula.supplier_id,
        base_price_ton=base,
        indexation_adjustment=indexation_adj,
        premium_discount_amount=premium_amt,
        volume_discount_amount=volume_disc_amt,
        logistics_cost_ton=logistics,
        penalty_per_day=penalty,
        final_price_ton=round(final_price, 2),
        currency=formula.currency,
        volume_tons=volume_tons,
        total_cost=round(final_price * volume_tons, 2),
        components=components,
    )


def _calc_indexation(formula: PricingFormula, indices: dict) -> float:
    """Рассчитать индексацию на основе внешних индексов."""
    desc = (formula.indexation.description if formula.indexation else "").lower()

    # CPI-индексация
    if "cpi" in desc or "ипц" in desc or "цен" in desc:
        cpi_current = indices.get("cpi", 100)
        cpi_base = indices.get("cpi_base", 100)
        if cpi_base > 0:
            return formula.base_price.value * (cpi_current / cpi_base - 1)

    # Индексация по курсу валют
    if "usd" in desc or "fx" in desc or "валют" in desc or "курс" in desc:
        fx_current = indices.get("usd_rub", 85)
        fx_base = indices.get("usd_rub_base", 85)
        if fx_base > 0 and formula.base_price.unit == "USD":
            return formula.base_price.value * (fx_current / fx_base - 1)

    # Индексация по сырью (LME, Platts и т.д.)
    if "сырьё" in desc or "lme" in desc or "platts" in desc or "алюмин" in desc:
        commodity_current = indices.get("commodity_price", 0)
        commodity_base = indices.get("commodity_base", 1)
        if commodity_base > 0:
            return formula.base_price.value * (commodity_current / commodity_base - 1)

    return 0.0


# ── Sensitivity analysis ─────────────────────────────────────────────────────

def sensitivity_analysis(
    formula: PricingFormula,
    volume_tons: float,
    market_indices: dict | None = None,
    delta_pct: float = 10.0,
    parameters: list[str] | None = None,
) -> list[SensitivityResult]:
    """Sensitivity-анализ: как изменение каждого параметра влияет на итоговую цену.

    Args:
        formula: формула ценообразования
        volume_tons: объём закупки
        market_indices: текущие рыночные индексы
        delta_pct: изменение параметра в % (по умолчанию ±10%)
        parameters: список параметров для анализа (None = все доступные)
    """
    if market_indices is None:
        market_indices = {}

    base_calc = calculate_price(formula, volume_tons, market_indices)
    base_price = base_calc.final_price_ton

    # Определяем какие параметры варьировать
    available_params = _get_sensitivity_params(formula, market_indices)
    if parameters:
        available_params = [p for p in available_params if p["name"] in parameters]

    results = []
    for param in available_params:
        # Вариация в +delta_pct%
        var_indices = market_indices.copy()
        var_formula = deepcopy(formula)

        if param["type"] == "index":
            var_indices[param["key"]] = param["value"] * (1 + delta_pct / 100)
        elif param["type"] == "base_price":
            var_formula.base_price = FormulaComponent(
                name="base_price",
                value=param["value"] * (1 + delta_pct / 100),
                unit=formula.currency,
                description=formula.base_price.description,
            )
        elif param["type"] == "premium":
            var_formula.premium_discount = FormulaComponent(
                name="premium_discount",
                value=param["value"] * (1 + delta_pct / 100),
                unit="%",
            )
        elif param["type"] == "logistics":
            var_formula.logistics_cost_per_ton = param["value"] * (1 + delta_pct / 100)

        var_calc = calculate_price(var_formula, volume_tons, var_indices)
        price_change = var_calc.final_price_ton - base_price
        price_change_pct = (price_change / base_price * 100) if base_price else 0

        results.append(SensitivityResult(
            parameter=param["name"],
            base_value=param["value"],
            delta_pct=delta_pct,
            price_before=base_price,
            price_after=var_calc.final_price_ton,
            price_change=round(price_change, 2),
            price_change_pct=round(price_change_pct, 2),
        ))

    return results


def _get_sensitivity_params(formula: PricingFormula, indices: dict) -> list[dict]:
    """Определить доступные параметры для sensitivity-анализа."""
    params = []

    # Базовая цена
    params.append({
        "name": "base_price",
        "type": "base_price",
        "key": "base_price",
        "value": formula.base_price.value,
    })

    # Курс валют
    if formula.indexation:
        desc = formula.indexation.description.lower()
        if "usd" in desc or "fx" in desc or "валют" in desc or "курс" in desc:
            params.append({
                "name": "usd_rub",
                "type": "index",
                "key": "usd_rub",
                "value": indices.get("usd_rub", 85),
            })
        if "cpi" in desc or "ипц" in desc:
            params.append({
                "name": "cpi",
                "type": "index",
                "key": "cpi",
                "value": indices.get("cpi", 100),
            })
        if "сырьё" in desc or "lme" in desc or "platts" in desc:
            params.append({
                "name": "commodity_price",
                "type": "index",
                "key": "commodity_price",
                "value": indices.get("commodity_price", 0),
            })

    # Премия/скидка
    if formula.premium_discount and formula.premium_discount.value != 0:
        params.append({
            "name": "premium_discount",
            "type": "premium",
            "key": "premium",
            "value": formula.premium_discount.value,
        })

    # Логистика
    if formula.logistics_cost_per_ton:
        params.append({
            "name": "logistics_cost",
            "type": "logistics",
            "key": "logistics",
            "value": formula.logistics_cost_per_ton,
        })

    return params


# ── Backtest ─────────────────────────────────────────────────────────────────

def backtest_formula(
    formula: PricingFormula,
    volume_tons: float,
    market_indices: dict,
    months: int = 6,
) -> list[BacktestResult]:
    """Backtest: сравнить расчётную цену по формуле с рыночными и экспортным паритетом за N месяцев."""
    with get_conn() as conn:
        # Рыночные цены
        rows = conn.execute("""
            SELECT
                strftime('%Y-%m', date) AS month,
                AVG(price_rub_per_ton) AS market_price
            FROM market_prices
            WHERE region = 'Россия'
              AND date >= DATE('now', ? || ' months')
            GROUP BY month
            ORDER BY month
        """, [f"-{months}"]).fetchall()

        # ponytail: Экспортный паритет = рыночная цена + логистика + порт + страховка
        # Get FX rate from market_prices
        fx_row = conn.execute("""
            SELECT AVG(price_rub_per_ton / NULLIF(price_usd_per_mt, 0)) AS fx_rate
            FROM market_prices
            WHERE region = 'Китай' AND price_usd_per_mt > 0
              AND date >= DATE('now', ? || ' months')
        """, [f"-{months}"]).fetchone()
        fx_rate = fx_row[0] if fx_row and fx_row[0] else 85

        parity_rows = conn.execute("""
            SELECT
                strftime('%Y-%m', date) AS month,
                AVG(price_usd_per_mt) * ? AS export_parity
            FROM market_prices
            WHERE region = 'Китай'
              AND date >= DATE('now', ? || ' months')
            GROUP BY month
            ORDER BY month
        """, [fx_rate, f"-{months}"]).fetchall()

    parity_map = {r[0]: r[1] or 0 for r in parity_rows}

    results = []
    cached_calc = calculate_price(formula, volume_tons, market_indices) if formula.formula_type == 'fixed' else None
    for row in rows:
        month_label = row[0]
        market_price = row[1] or 0
        export_parity = parity_map.get(month_label, 0)

        calc = cached_calc if formula.formula_type == 'fixed' else calculate_price(formula, volume_tons, market_indices)
        formula_price = calc.final_price_ton

        diff_rub = formula_price - market_price
        diff_pct = (diff_rub / market_price * 100) if market_price else 0

        # Если бы мы зафиксировали: текущая рыночная - наша фиксированная
        savings = market_price - formula_price if formula.formula_type == "fixed" else 0

        results.append(BacktestResult(
            period=month_label,
            formula_price_avg=round(formula_price, 2),
            market_price_avg=round(market_price, 2),
            export_parity_avg=round(export_parity, 2),
            diff_rub=round(diff_rub, 2),
            diff_pct=round(diff_pct, 2),
            savings_if_fixed=round(savings, 2),
            currency=formula.currency,
        ))

    return results


# ── Comparison ───────────────────────────────────────────────────────────────

def compare_formulas(
    contract_ids: list[str],
    volume_tons: float,
    market_indices: dict | None = None,
) -> list[dict]:
    """Сравнить формулы цен по нескольким контрактам."""
    if market_indices is None:
        market_indices = {}

    results = []
    for cid in contract_ids:
        formulas = load_formulas(contract_id=cid)
        if not formulas:
            continue
        f = formulas[0]
        calc = calculate_price(f, volume_tons, market_indices)

        results.append({
            "contract_id": cid,
            "supplier_id": f.supplier_id,
            "formula_type": f.formula_type,
            "base_price": f.base_price.value,
            "final_price_ton": calc.final_price_ton,
            "total_cost": calc.total_cost,
            "currency": f.currency,
            "components": [
                {"name": c.name, "value": c.value, "unit": c.unit, "description": c.description}
                for c in calc.components
            ],
        })

    results.sort(key=lambda x: x["final_price_ton"])
    return results


# ── Discount analysis ────────────────────────────────────────────────────────

def analyze_volume_discounts(formula: PricingFormula) -> dict:
    """Анализ прогрессивной шкалы скидок за объём."""
    if not formula.volume_discount_threshold:
        return {"has_discount": False}

    threshold = formula.volume_discount_threshold
    discount_pct = formula.volume_discount_pct or 0

    # Модельные объёмы для анализа
    test_volumes = [100, 300, 500, 800, 1000, 1500, 2000, 3000, 5000]
    tiers = []

    for vol in test_volumes:
        has_discount = vol >= threshold
        # calculate_price уже применяет volume discount — используем базовую цену
        # чтобы показать эффект именно от порога скидки
        effective_price = formula.base_price.value
        if has_discount:
            effective_price = effective_price * (1 - discount_pct / 100)

        tiers.append({
            "volume_tons": vol,
            "has_discount": has_discount,
            "discount_pct": discount_pct if has_discount else 0,
            "effective_price": round(effective_price, 2),
            "savings_per_ton": round(formula.base_price.value - effective_price, 2),
            "total_savings": round((formula.base_price.value - effective_price) * vol, 2),
        })

    return {
        "has_discount": True,
        "threshold_tons": threshold,
        "discount_pct": discount_pct,
        "break_even_volume": threshold,
        "tiers": tiers,
    }
