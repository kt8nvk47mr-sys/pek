"""Inventory router: остатки на складах."""
from fastapi import APIRouter, Depends, Query

from ..routers.auth import current_user_if_required
from ..services.data_service import get_inventory, count_inventory, get_inventory_sparkline

router = APIRouter(dependencies=[Depends(current_user_if_required)])


@router.get("/")
def list_inventory(
    material_type: str | None = Query(None),
    plant: str | None = Query(None),
    search: str | None = Query(None, description="Поиск по площадке, складу, марке"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
):
    offset = (page - 1) * page_size
    items = get_inventory(
        limit=page_size, offset=offset,
        material_type=material_type, plant=plant, search=search,
    )
    total = count_inventory(material_type=material_type, plant=plant, search=search)
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/sparkline")
def inventory_sparkline():
    """Тренд остатков по складам для sparklines."""
    return get_inventory_sparkline()
