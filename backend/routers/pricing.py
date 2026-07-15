"""API роутер для модуля ценообразования контрактов."""
from datetime import date
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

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

router = APIRouter()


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
    formulas = load_formulas(contract_id=None)
    for f in formulas:
        if f.formula_id == formula_id:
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
    raise HTTPException(status_code=404, detail=f"Formula {formula_id} not found")


@router.post("/calculate")
def api_calculate_price(req: PriceRequest):
    """Рассчитать цену по формуле контракта."""
    formulas = load_formulas(contract_id=req.contract_id)
    if not formulas:
        raise HTTPException(
            status_code=404,
            detail=f"No active formula for contract {req.contract_id}",
        )

    formula = formulas[0]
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
    formulas = load_formulas(contract_id=req.contract_id)
    if not formulas:
        raise HTTPException(
            status_code=404,
            detail=f"No active formula for contract {req.contract_id}",
        )

    formula = formulas[0]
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
    formulas = load_formulas(contract_id=req.contract_id)
    if not formulas:
        raise HTTPException(
            status_code=404,
            detail=f"No active formula for contract {req.contract_id}",
        )

    formula = formulas[0]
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
    formulas = load_formulas(contract_id=contract_id)
    if not formulas:
        raise HTTPException(
            status_code=404,
            detail=f"No active formula for contract {contract_id}",
        )
    return analyze_volume_discounts(formulas[0])


# ── Helpers ──────────────────────────────────────────────────────────────────

def _indices_to_dict(indices: MarketIndices | None) -> dict:
    if not indices:
        return {}
    return {k: v for k, v in indices.model_dump().items() if v is not None}
