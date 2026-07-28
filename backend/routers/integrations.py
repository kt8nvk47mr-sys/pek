"""Integration endpoints (stubs — external systems not configured)."""
from fastapi import APIRouter, Depends

from ..routers.auth import current_user_if_required

router = APIRouter(dependencies=[Depends(current_user_if_required)])


@router.get("/erp/status")
def erp_status():
    return {"configured": False, "message": "1C ERP integration not configured"}


@router.get("/mes/status")
def mes_status():
    return {"configured": False, "message": "MES/SCADA integration not configured"}
