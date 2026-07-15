"""Alerts router: уведомления и проверка условий."""
from fastapi import APIRouter

from ..services.alerts_service import get_all_alerts, get_alerts_summary

router = APIRouter()


@router.get("/")
def list_alerts():
    """Все активные алерты."""
    return {"alerts": get_all_alerts()}


@router.get("/summary")
def alerts_summary():
    """Краткая сводка по алертам."""
    return get_alerts_summary()
