"""Quality router: результаты анализа качества."""
from fastapi import APIRouter, Depends, Query

from ..routers.auth import current_user_if_required
from ..services.data_service import get_quality, count_quality

router = APIRouter(dependencies=[Depends(current_user_if_required)])


@router.get("/")
def list_quality(
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=200),
    pass_tu: int | None = Query(None, description="0=брак, 1=норма"),
):
    """Список записей качества с пагинацией и фильтрами."""
    offset = (page - 1) * page_size
    items = get_quality(limit=page_size, offset=offset, pass_tu=pass_tu)
    total = count_quality(pass_tu=pass_tu)
    return {"items": items, "total": total}


@router.get("/count")
def quality_count(pass_tu: int | None = None):
    """Количество записей качества."""
    return {"count": count_quality(pass_tu=pass_tu)}
