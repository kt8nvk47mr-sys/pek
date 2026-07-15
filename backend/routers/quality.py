"""Quality router."""
from fastapi import APIRouter

from ..services.data_service import get_quality

router = APIRouter()


@router.get("/")
def list_quality(limit: int = 100):
    return get_quality(limit)
