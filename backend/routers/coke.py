"""Petroleum Coke router."""
from fastapi import APIRouter, Depends, Query

from ..routers.auth import current_user_if_required
from ..services.data_service import get_petroleum_coke, get_coke_summary, count_petroleum_coke

router = APIRouter(dependencies=[Depends(current_user_if_required)])


@router.get("/")
def list_coke(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
):
    offset = (page - 1) * page_size
    items = get_petroleum_coke(limit=page_size, offset=offset)
    total = count_petroleum_coke()
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/summary")
def coke_summary():
    return get_coke_summary()
