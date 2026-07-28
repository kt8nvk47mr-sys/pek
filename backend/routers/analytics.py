"""Analytics router: графики, сравнения, тренды."""
from fastapi import APIRouter, Depends, Query

from ..routers.auth import current_user_if_required
from ..services.data_service import (
    get_price_trend,
    get_market_comparison,
    get_supplier_comparison,
    get_seasonal_heatmap,
    run_query,
)

router = APIRouter(dependencies=[Depends(current_user_if_required)])


@router.get("/price-trend")
def price_trend(months: int = Query(12, ge=1, le=60)):
    return get_price_trend(months)


@router.get("/market-comparison")
def market_comparison():
    return get_market_comparison()


@router.get("/supplier-comparison")
def supplier_comparison():
    return get_supplier_comparison()


@router.get("/seasonal-heatmap")
def seasonal_heatmap():
    """Сезонные закупки по месяцам и площадкам."""
    return get_seasonal_heatmap()


@router.get("/global-flows")
def global_flows():
    """Мировые потоки пека и кокса для карты."""
    df = run_query("SELECT * FROM global_trade_flows ORDER BY volume_tons DESC")
    if df is None or df.empty:
        return {"flows": []}
    return {"flows": df.to_dict(orient="records")}
