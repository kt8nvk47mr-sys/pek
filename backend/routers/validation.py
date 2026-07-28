"""Data validation router (stub)."""
from fastapi import APIRouter, Depends

from ..routers.auth import current_user_if_required

router = APIRouter(dependencies=[Depends(current_user_if_required)])


@router.get("/summary")
def get_validation_summary():
    return {"status": "ok", "message": "Validation service simplified"}
