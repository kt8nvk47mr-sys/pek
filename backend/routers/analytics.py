"""Analytics router: графики, сравнения, тренды."""
from fastapi import APIRouter

from ..services.data_service import (
    get_price_trend,
    get_market_comparison,
    get_supplier_comparison,
)

router = APIRouter()


@router.get("/price-trend")
def price_trend(months: int = 12):
    return get_price_trend(months)


@router.get("/market-comparison")
def market_comparison():
    return get_market_comparison()


@router.get("/supplier-comparison")
def supplier_comparison():
    return get_supplier_comparison()
