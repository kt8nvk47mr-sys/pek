"""Purchases router."""
from fastapi import APIRouter, Depends, Query

from ..routers.auth import current_user_if_required
from ..services.data_service import get_purchases, get_purchases_summary, count_purchases

router = APIRouter(dependencies=[Depends(current_user_if_required)])


@router.get("/")
def list_purchases(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
    status: str | None = Query(None),
    supplier: str | None = Query(None),
    date_from: str | None = Query(None, description="YYYY-MM-DD"),
    date_to: str | None = Query(None, description="YYYY-MM-DD"),
    search: str | None = Query(None, description="Поиск по ID, поставщику, заметкам"),
):
    offset = (page - 1) * page_size
    items = get_purchases(
        limit=page_size, offset=offset,
        status=status, supplier=supplier,
        date_from=date_from, date_to=date_to, search=search,
    )
    total = count_purchases(
        status=status, supplier=supplier,
        date_from=date_from, date_to=date_to, search=search,
    )
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/summary")
def purchases_summary():
    return get_purchases_summary()
