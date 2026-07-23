"""Alerts router: уведомления и проверка условий."""
from fastapi import APIRouter, HTTPException

from ..services.alerts_service import (
    get_all_alerts, get_alerts_summary,
    acknowledge_alert, dismiss_alert,
)

router = APIRouter()


@router.get("/check")
def check_alerts_endpoint():
    from ..services.alerter_engine import check_alerts
    return {"alerts": check_alerts()}


@router.get("/")
def list_alerts(include_dismissed: bool = False):
    """Все активные алерты."""
    return {"alerts": get_all_alerts(include_dismissed=include_dismissed)}


@router.get("/summary")
def alerts_summary():
    """Краткая сводка по алертам."""
    return get_alerts_summary()


@router.post("/{alert_id}/acknowledge")
def ack_alert(alert_id: str):
    """Подтвердить прочтение алерта."""
    return acknowledge_alert(alert_id)


@router.delete("/{alert_id}")
def delete_alert(alert_id: str):
    """Скрыть алерт (dismiss)."""
    return dismiss_alert(alert_id)
