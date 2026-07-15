"""Suppliers router."""
from fastapi import APIRouter

from ..services.data_service import get_suppliers, get_supplier_comparison

router = APIRouter()


@router.get("/")
def list_suppliers():
    return get_suppliers()


@router.get("/comparison")
def supplier_comparison():
    return get_supplier_comparison()
