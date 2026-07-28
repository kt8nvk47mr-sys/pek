"""Suppliers router."""
from fastapi import APIRouter, Depends

from ..routers.auth import current_user_if_required
from ..services.data_service import get_suppliers, get_supplier_comparison

router = APIRouter(dependencies=[Depends(current_user_if_required)])


@router.get("/")
def list_suppliers():
    return get_suppliers()


@router.get("/comparison")
def supplier_comparison():
    return get_supplier_comparison()
