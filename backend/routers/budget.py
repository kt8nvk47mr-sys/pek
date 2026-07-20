"""Budget router: сравнение бюджета и факта."""
from fastapi import APIRouter, Query

from ..services.budget_service import get_budget_vs_fact, get_budget_treemap

router = APIRouter()


@router.get("/")
def budget_comparison(year: int = Query(2025, ge=2020, le=2030)):
    """Сравнение плановых и фактических затрат."""
    return get_budget_vs_fact(year)


@router.get("/treemap")
def budget_treemap(year: int = Query(2025, ge=2020, le=2030)):
    """Агрегация бюджета по категориям для treemap."""
    return get_budget_treemap(year)
