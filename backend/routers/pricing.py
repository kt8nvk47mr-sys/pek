"""API роутер для модуля ценообразования контрактов."""
import json
import os
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from ..routers.auth import current_user_if_required
from ..services.pricing_service import (
    PriceCalculation,
    PricingFormula,
    SensitivityResult,
    BacktestResult,
    calculate_price,
    load_formulas,
    sensitivity_analysis,
    backtest_formula,
    compare_formulas,
    analyze_volume_discounts,
)

router = APIRouter(dependencies=[Depends(current_user_if_required)])

_DEFAULT_LOGISTICS = {
    "РусКокс": 3500, "КузбассКокс": 4000, "ЕВРАЗ-ЗапСибКокс": 4200,
    "Himadri Speciality": 12000, "Rain Carbon": 15000, "JFE Chemical": 14000,
    "Deza": 8000,
}


def _get_logistics_costs() -> dict[str, int]:
    raw = os.getenv("LOGISTICS_COSTS")
    if raw:
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            pass
    return _DEFAULT_LOGISTICS


def _require_formula(contract_id: str) -> PricingFormula:
    """Загрузить формулу по contract_id или 404."""
    formulas = load_formulas(contract_id=contract_id)
    if not formulas:
        raise HTTPException(
            status_code=404,
            detail=f"No active formula for contract {contract_id}",
        )
    return formulas[0]


# ── Request/Response models ──────────────────────────────────────────────────

class MarketIndices(BaseModel):
    """Текущие рыночные индексы для расчёта."""
    usd_rub: Optional[float] = Field(None, description="Курс USD/RUB")
    usd_rub_base: Optional[float] = Field(None, description="Курс USD/RUB при подписании контракта")
    cpi: Optional[float] = Field(None, description="Текущий CPI (база=100)")
    cpi_base: Optional[float] = Field(None, description="CPI при подписании контракта")
    commodity_price: Optional[float] = Field(None, description="Цена сырья (LME/Platts)")
    commodity_base: Optional[float] = Field(None, description="Базовая цена сырья при подписании")
    lme_aluminum: Optional[float] = Field(None, description="Цена алюминия LME, USD/т")


class PriceRequest(BaseModel):
    """Запрос на расчёт цены."""
    contract_id: str = Field(..., description="ID контракта")
    volume_tons: float = Field(..., gt=0, description="Объём закупки, тонн")
    market_indices: Optional[MarketIndices] = None


class SensitivityRequest(BaseModel):
    """Запрос на sensitivity-анализ."""
    contract_id: str = Field(..., description="ID контракта")
    volume_tons: float = Field(..., gt=0, description="Объём закупки, тонн")
    market_indices: Optional[MarketIndices] = None
    delta_pct: float = Field(10.0, description="Изменение параметра, %")
    parameters: Optional[list[str]] = Field(None, description="Параметры для анализа")


class BacktestRequest(BaseModel):
    """Запрос на backtest формулы."""
    contract_id: str = Field(..., description="ID контракта")
    volume_tons: float = Field(..., gt=0, description="Объём закупки, тонн")
    market_indices: Optional[MarketIndices] = None
    months: int = Field(6, ge=1, le=24, description="Количество месяцев для backtest")


class CompareRequest(BaseModel):
    """Запрос на сравнение формул."""
    contract_ids: list[str] = Field(..., min_length=2, description="ID контрактов для сравнения")
    volume_tons: float = Field(..., gt=0, description="Объём закупки, тонн")
    market_indices: Optional[MarketIndices] = None


# ── Endpoints ────────────────────────────────────────────────────────────────

@router.get("/formulas")
def list_formulas(
    contract_id: Optional[str] = Query(None, description="Фильтр по контракту"),
    supplier_id: Optional[str] = Query(None, description="Фильтр по поставщику"),
):
    """Получить список формул ценообразования."""
    formulas = load_formulas(contract_id=contract_id, supplier_id=supplier_id)
    return {
        "count": len(formulas),
        "formulas": [
            {
                "formula_id": f.formula_id,
                "contract_id": f.contract_id,
                "supplier_id": f.supplier_id,
                "formula_type": f.formula_type,
                "base_price": f.base_price.value,
                "currency": f.currency,
                "indexation": f.indexation.description if f.indexation else None,
                "premium_discount": f.premium_discount.value if f.premium_discount else None,
                "volume_discount_threshold": f.volume_discount_threshold,
                "volume_discount_pct": f.volume_discount_pct,
                "logistics_cost_per_ton": f.logistics_cost_per_ton,
                "logistics_included": f.logistics_included,
                "penalty_per_day_pct": f.penalty_per_day_pct,
                "valid_from": f.valid_from,
                "valid_to": f.valid_to,
                "notes": f.notes,
            }
            for f in formulas
        ],
    }


@router.get("/formulas/{formula_id}")
def get_formula(formula_id: str):
    """Получить формулу по ID."""
    formulas = load_formulas(formula_id=formula_id)
    if not formulas:
        raise HTTPException(status_code=404, detail=f"Formula {formula_id} not found")
    f = formulas[0]
    return {
        "formula_id": f.formula_id,
        "contract_id": f.contract_id,
        "supplier_id": f.supplier_id,
        "formula_type": f.formula_type,
        "base_price": {
            "value": f.base_price.value,
            "unit": f.base_price.unit,
            "description": f.base_price.description,
        },
        "indexation": {
            "description": f.indexation.description,
            "unit": f.indexation.unit,
        } if f.indexation else None,
        "premium_discount": {
            "value": f.premium_discount.value,
            "unit": f.premium_discount.unit,
        } if f.premium_discount else None,
        "volume_discount": {
            "threshold_tons": f.volume_discount_threshold,
            "discount_pct": f.volume_discount_pct,
        } if f.volume_discount_threshold else None,
        "logistics": {
            "cost_per_ton": f.logistics_cost_per_ton,
            "included": f.logistics_included,
        } if f.logistics_cost_per_ton else None,
        "penalty_per_day_pct": f.penalty_per_day_pct,
        "currency": f.currency,
        "valid_from": f.valid_from,
        "valid_to": f.valid_to,
        "notes": f.notes,
    }


@router.post("/calculate")
def api_calculate_price(req: PriceRequest):
    """Рассчитать цену по формуле контракта."""
    formula = _require_formula(req.contract_id)
    indices = _indices_to_dict(req.market_indices)
    calc = calculate_price(formula, req.volume_tons, indices)

    return {
        "formula_id": calc.formula_id,
        "contract_id": calc.contract_id,
        "supplier_id": calc.supplier_id,
        "formula_type": formula.formula_type,
        "breakdown": {
            "base_price_ton": calc.base_price_ton,
            "indexation_adjustment": calc.indexation_adjustment,
            "premium_discount_amount": calc.premium_discount_amount,
            "volume_discount_amount": calc.volume_discount_amount,
            "logistics_cost_ton": calc.logistics_cost_ton,
            "penalty_per_day": calc.penalty_per_day,
        },
        "final_price_ton": calc.final_price_ton,
        "currency": calc.currency,
        "volume_tons": calc.volume_tons,
        "total_cost": calc.total_cost,
        "components": [
            {"name": c.name, "value": c.value, "unit": c.unit, "description": c.description}
            for c in calc.components
        ],
    }


@router.post("/sensitivity")
def api_sensitivity(req: SensitivityRequest):
    """Sensitivity-анализ: влияние параметров на цену."""
    formula = _require_formula(req.contract_id)
    indices = _indices_to_dict(req.market_indices)
    results = sensitivity_analysis(
        formula, req.volume_tons, indices,
        delta_pct=req.delta_pct,
        parameters=req.parameters,
    )

    base_calc = calculate_price(formula, req.volume_tons, indices)

    return {
        "contract_id": req.contract_id,
        "formula_type": formula.formula_type,
        "base_price_ton": base_calc.final_price_ton,
        "currency": formula.currency,
        "delta_pct": req.delta_pct,
        "results": [
            {
                "parameter": r.parameter,
                "base_value": r.base_value,
                "delta_pct": r.delta_pct,
                "price_before": r.price_before,
                "price_after": r.price_after,
                "price_change": r.price_change,
                "price_change_pct": r.price_change_pct,
            }
            for r in results
        ],
    }


@router.post("/backtest")
def api_backtest(req: BacktestRequest):
    """Backtest: сравнение формулы с рыночными ценами за N месяцев."""
    formula = _require_formula(req.contract_id)
    indices = _indices_to_dict(req.market_indices)
    results = backtest_formula(formula, req.volume_tons, indices, req.months)

    # Агрегация
    if results:
        avg_formula = sum(r.formula_price_avg for r in results) / len(results)
        avg_market = sum(r.market_price_avg for r in results) / len(results)
        total_savings = sum(r.savings_if_fixed for r in results)
    else:
        avg_formula = avg_market = total_savings = 0

    return {
        "contract_id": req.contract_id,
        "formula_type": formula.formula_type,
        "months": req.months,
        "summary": {
            "avg_formula_price": round(avg_formula, 2),
            "avg_market_price": round(avg_market, 2),
            "avg_diff_rub": round(avg_formula - avg_market, 2),
            "avg_diff_pct": round((avg_formula - avg_market) / avg_market * 100, 2) if avg_market else 0,
            "total_savings_if_fixed": round(total_savings, 2),
        },
        "monthly": [
            {
                "period": r.period,
                "formula_price": r.formula_price_avg,
                "market_price": r.market_price_avg,
                "export_parity": r.export_parity_avg,
                "diff_rub": r.diff_rub,
                "diff_pct": r.diff_pct,
                "savings_if_fixed": r.savings_if_fixed,
            }
            for r in results
        ],
    }


@router.post("/compare")
def api_compare(req: CompareRequest):
    """Сравнение формул цен по нескольким контрактам."""
    indices = _indices_to_dict(req.market_indices)
    results = compare_formulas(req.contract_ids, req.volume_tons, indices)

    if not results:
        raise HTTPException(status_code=404, detail="No formulas found for given contracts")

    return {
        "volume_tons": req.volume_tons,
        "currency": results[0]["currency"],
        "contracts": results,
        "cheapest": results[0]["contract_id"],
        "most_expensive": results[-1]["contract_id"],
        "price_spread": round(results[-1]["final_price_ton"] - results[0]["final_price_ton"], 2),
    }


@router.get("/volume-discount/{contract_id}")
def api_volume_discount(contract_id: str):
    """Анализ прогрессивной шкалы скидок за объём."""
    formula = _require_formula(contract_id)
    return analyze_volume_discounts(formula)


# ── Export Parity & Netback ──────────────────────────────────────────────────

@router.get("/export-parity")
def api_export_parity():
    """Расчёт экспортного паритета по поставщикам."""
    from ..services.data_service import run_query

    results = run_query("""
        SELECT
            supplier_name,
            ROUND(AVG(price_per_ton), 2) AS avg_domestic_price,
            COUNT(*) AS deliveries
        FROM purchases
        WHERE status = 'delivered'
        GROUP BY supplier_name
        ORDER BY avg_domestic_price
    """)

    if results is None or results.empty:
        return {"parity": []}

    # ponytail: экспортный паритет = базовая цена + логистика + порт + страховка
    # Упрощённый расчёт на основе имеющихся данных
    port_charges = 2000  # ponytail: фиксированные портовые сборы
    insurance_pct = 0.01  # ponytail: 1% от стоимости

    parity_data = []
    for _, row in results.iterrows():
        name = row["supplier_name"]
        domestic = row["avg_domestic_price"]
        logistics = _get_logistics_costs().get(name, 5000)
        insurance = domestic * insurance_pct
        export_parity = domestic + logistics + port_charges + insurance

        parity_data.append({
            "supplier_name": name,
            "domestic_price": domestic,
            "logistics_cost": logistics,
            "port_charges": port_charges,
            "insurance": round(insurance, 2),
            "export_parity": round(export_parity, 2),
            "deliveries": row["deliveries"],
        })

    return {"parity": parity_data}


@router.get("/netback")
def api_netback():
    """Расчёт нетбэков по поставщикам (selling price - all costs)."""
    from ..services.data_service import run_query

    results = run_query("""
        SELECT
            p.supplier_name,
            ROUND(AVG(p.price_per_ton), 2) AS avg_purchase_price,
            COUNT(*) AS deliveries
        FROM purchases p
        WHERE p.status = 'delivered'
        GROUP BY p.supplier_name
    """)

    market_results = run_query("""
        SELECT
            ROUND(AVG(price_usd_per_mt), 2) AS avg_selling_price_usd,
            ROUND(AVG(price_rub_per_ton / NULLIF(price_usd_per_mt, 0)), 2) AS avg_fx_rate
        FROM market_prices
        WHERE region = 'Китай' AND price_usd_per_mt > 0
    """)

    if results is None or results.empty:
        return {"netbacks": []}

    selling_usd = market_results.iloc[0]["avg_selling_price_usd"] if market_results is not None and not market_results.empty else 450
    fx_rate = market_results.iloc[0]["avg_fx_rate"] if market_results is not None and not market_results.empty and market_results.iloc[0]["avg_fx_rate"] else 85

    netback_data = []
    for _, row in results.iterrows():
        name = row["supplier_name"]
        purchase_price = row["avg_purchase_price"]
        logistics = _get_logistics_costs().get(name, 5000)
        total_cost = purchase_price + logistics
        selling_price_rub = selling_usd * fx_rate
        netback = selling_price_rub - total_cost
        margin_pct = (netback / total_cost * 100) if total_cost else 0

        netback_data.append({
            "supplier_name": name,
            "purchase_price": purchase_price,
            "logistics_cost": logistics,
            "total_cost": round(total_cost, 2),
            "selling_price_rub": round(selling_price_rub, 2),
            "netback": round(netback, 2),
            "margin_pct": round(margin_pct, 1),
            "deliveries": row["deliveries"],
        })

    return {"netbacks": netback_data, "selling_usd": selling_usd, "fx_rate": fx_rate}


@router.post("/upload-formula")
async def api_upload_formula(file: bytes):
    """Загрузка формулы из Word-документа (.docx)."""
    if len(file) > 1_048_576:  # 1 MB
        raise HTTPException(status_code=413, detail="File too large (max 1 MB)")
    try:
        from docx import Document
        import io

        doc = Document(io.BytesIO(file))
        text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])

        # ponytail: простой парсинг — ищем ключевые слова
        import re

        formula_data = {
            "raw_text": text[:2000],  # ограничиваем для ответа
            "base_price": None,
            "indexation": None,
            "premium": None,
            "currency": "RUB",
        }

        # Ищем базовую цену
        price_match = re.search(r'(?:базов|цена|price)[\s:]*([\d\s,.]+)', text, re.IGNORECASE)
        if price_match:
            price_str = price_match.group(1).replace(" ", "").replace(",", ".")
            try:
                formula_data["base_price"] = float(re.sub(r'[^\d.]', '', price_str))
            except ValueError:
                pass

        # Ищем валюту
        if "USD" in text.upper() or "$" in text:
            formula_data["currency"] = "USD"

        # Ищем индексацию
        if re.search(r'(CPI|ИПЦ|индексац|indexation)', text, re.IGNORECASE):
            formula_data["indexation"] = "CPI"
        elif re.search(r'(FX|курс|валют)', text, re.IGNORECASE):
            formula_data["indexation"] = "FX"

        # Ищем премию/скидку
        premium_match = re.search(r'(?:премия|скидка|premium|discount)[\s:]*([+-]?[\d,.]+)', text, re.IGNORECASE)
        if premium_match:
            try:
                formula_data["premium"] = float(premium_match.group(1).replace(",", "."))
            except ValueError:
                pass

        return {
            "status": "parsed",
            "formula": formula_data,
            "message": "Формула распознана. Используйте /api/pricing/calculate для расчёта.",
        }

    except ImportError:
        raise HTTPException(status_code=500, detail="python-docx not installed")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error parsing document: {str(e)}")


# ── Helpers ──────────────────────────────────────────────────────────────────

def _indices_to_dict(indices: MarketIndices | None) -> dict:
    if not indices:
        return {}
    return {k: v for k, v in indices.model_dump().items() if v is not None}
