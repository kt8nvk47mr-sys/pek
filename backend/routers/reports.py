"""Reports router: PDF and scheduled reports."""
from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse

from ..routers.auth import current_user_if_required

router = APIRouter(dependencies=[Depends(current_user_if_required)])


@router.get("/{report_type}")
def get_report(
    report_type: str,
    date_from: str | None = Query(None, description="Начало периода (YYYY-MM-DD)"),
    date_to: str | None = Query(None, description="Конец периода (YYYY-MM-DD)"),
):
    """Генерация отчёта по типу: kpi, procurement, quality."""
    from ..services.report_service import generate_report
    return generate_report(report_type, date_from=date_from, date_to=date_to)


@router.get("/available/list")
def list_reports():
    """Список доступных типов отчётов."""
    return {
        "reports": [
            {"type": "kpi", "name": "KPI Отчёт", "description": "Ключевые показатели: объём, цена, брак"},
            {"type": "procurement", "name": "Отчёт по закупкам", "description": "Детальный отчёт по закупкам КУП и кокса"},
            {"type": "quality", "name": "Отчёт по качеству", "description": "Анализ качества: прохождение ТУ, отклонения"},
        ]
    }
