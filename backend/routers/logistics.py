"""Logistics router: трекинг поставок."""
from fastapi import APIRouter, Depends, Query

from ..routers.auth import current_user_if_required
from ..services.data_service import get_logistics, count_logistics, count_logistics_by_status

router = APIRouter(dependencies=[Depends(current_user_if_required)])


@router.get("/")
def list_logistics(
    status: str | None = Query(None),
    transporter: str | None = Query(None),
    date_from: str | None = Query(None, description="ETA от (YYYY-MM-DD)"),
    date_to: str | None = Query(None, description="ETA до (YYYY-MM-DD)"),
    search: str | None = Query(None, description="Поиск по ID закупки, перевозчику"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
):
    offset = (page - 1) * page_size
    items = get_logistics(
        status=status, limit=page_size, offset=offset,
        transporter=transporter, date_from=date_from, date_to=date_to, search=search,
    )
    total = count_logistics(
        status=status, transporter=transporter,
        date_from=date_from, date_to=date_to, search=search,
    )
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/counts")
def logistics_counts():
    return count_logistics_by_status()
