"""Export router: генерация CSV/Excel/PDF файлов, email-digest."""
import io
import os
import tempfile
import time
from collections import defaultdict
from datetime import date
from typing import Any

import pandas as pd
from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import FileResponse, StreamingResponse

from ..services.data_service import get_connection

_export_hits: dict[str, list[float]] = defaultdict(list)

router = APIRouter()

# ── Role → export format mapping ─────────────────────────────────────────
# zakupshchik / analitik  →  Excel (tabular data)
# rukovoditel / director  →  PDF  (summary reports)
ROLE_EXPORT_FORMAT = {
    "zakupshchik": "excel",
    "analitik": "excel",
    "rukovoditel": "pdf",
    "director": "pdf",
}

# Queries per role for role-based export
ROLE_QUERIES = {
    "zakupshchik": {
        "title": "Закупки — статус отправлений",
        "sql": "SELECT * FROM logistics ORDER BY eta_date",
    },
    "analitik": {
        "title": "Аналитика — последние закупки",
        "sql": "SELECT * FROM purchases ORDER BY date DESC LIMIT 200",
    },
    "rukovoditel": {
        "title": "Руководитель — сводка по бюджету и рискам",
        "sql": None,  # uses report_service
    },
    "director": {
        "title": "Директор — сводный отчёт",
        "sql": None,  # uses report_service
    },
}

# ── Role-based export endpoints ────────────────────────────────────────────

@router.get("/role/{role}")
def export_role(
    role: str,
    request: Request,
    format: str | None = Query(None, pattern="^(xlsx|pdf)$", description="Принудительный формат"),
):
    """Ролевой экспорт: zakupshchik/analitik → Excel, rukovoditel/director → PDF."""
    client_ip = request.client.host if request.client else "unknown"
    now = time.time()
    _export_hits[client_ip] = [t for t in _export_hits[client_ip] if now - t < 60]
    if len(_export_hits[client_ip]) >= 10:
        raise HTTPException(status_code=429, detail="Export rate limit exceeded (10/min)")
    _export_hits[client_ip].append(now)

    role = role.lower()
    if role not in ROLE_EXPORT_FORMAT:
        raise HTTPException(
            status_code=400,
            detail=f"Неизвестная роль: {role}. Доступные: {list(ROLE_EXPORT_FORMAT.keys())}",
        )

    export_fmt = format or ROLE_EXPORT_FORMAT[role]
    cfg = ROLE_QUERIES[role]

    if export_fmt == "xlsx":
        conn = get_connection()
        try:
            df = pd.read_sql(cfg["sql"], conn) if cfg["sql"] else pd.DataFrame()
        finally:
            conn.close()

        if df.empty:
            raise HTTPException(status_code=404, detail="Нет данных для экспорта")
        df = df.fillna("")

        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name=role[:31])
        buf.seek(0)
        filename = f"{role}_{date.today().isoformat()}.xlsx"
        return StreamingResponse(
            buf,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    # PDF path
    return _generate_role_pdf(role, cfg["title"])


def _generate_role_pdf(role: str, title: str) -> FileResponse:
    """Build a PDF report for a leadership role."""
    from ..services.report_service import generate_pdf_report
    from ..services.data_service import run_query

    # Assemble data dict depending on role
    data: dict[str, Any] = {}

    if role == "rukovoditel":
        budget_df = run_query("""
            SELECT category as material_category,
                   SUM(planned_amount_rub) as planned,
                   SUM(planned_volume_tons) as planned_volume
            FROM budget_plan GROUP BY category
        """)
        risk_df = run_query("""
            SELECT s.name, COUNT(CASE WHEN l.deviation_days > 0 THEN 1 END) as delays
            FROM suppliers s
            LEFT JOIN purchases p ON s.supplier_id = p.supplier_id
            LEFT JOIN logistics l ON p.purchase_id = l.purchase_id
            GROUP BY s.name HAVING delays > 0 ORDER BY delays DESC
        """)
        if budget_df is not None and not budget_df.empty:
            data["Бюджет по категориям"] = budget_df
        if risk_df is not None and not risk_df.empty:
            data["Риски по поставщикам"] = risk_df
    elif role == "director":
        cost_df = run_query("""
            SELECT material_grade, SUM(total_cost) as total
            FROM purchases GROUP BY material_grade ORDER BY total DESC
        """)
        trend_df = run_query("""
            SELECT strftime('%Y-%m', date) as month, SUM(total_cost) as total
            FROM purchases WHERE date >= date('now', '-12 months')
            GROUP BY month ORDER BY month
        """)
        if cost_df is not None and not cost_df.empty:
            data["Стоимость по маркам"] = cost_df
        if trend_df is not None and not trend_df.empty:
            data["Тренд по месяцам"] = trend_df

    if not data:
        data["Информация"] = "Нет данных для отчёта"

    output_path = os.path.join(tempfile.gettempdir(), f"{role}_report_{date.today().isoformat()}.pdf")
    generate_pdf_report(data, f"GenBI — {title}", output_path)
    return FileResponse(output_path, media_type="application/pdf", filename=f"{role}_report.pdf")


# ── Email digest ──────────────────────────────────────────────────────────

@router.get("/email-digest")
def send_email_digest(
    to: str | None = Query(None, description="Email получателя"),
):
    """Сформировать и отправить email-digest с текущими алертами."""
    from ..services.alerter_engine import check_alerts
    from ..integrations.email_service import send_alert_email

    alerts = check_alerts()
    if not alerts:
        return {"message": "Нет алертов для отправки", "sent": False}

    body = "<h1>GenBI — Ежедневный дайджест</h1><ul>"
    for a in alerts:
        body += f"<li><b>{a['severity'].upper()}</b>: {a['message']} ({a.get('count', '?')})</li>"
    body += "</ul>"

    recipient = to or os.getenv("ALERT_EMAIL", "admin@example.com")
    sent = send_alert_email(recipient, "GenBI Daily Digest", body)
    return {"sent": sent, "alert_count": len(alerts), "to": recipient}


TABLES = {
    "purchases": "SELECT * FROM purchases ORDER BY date DESC",
    "quality": "SELECT * FROM quality ORDER BY analysis_date DESC",
    "suppliers": "SELECT * FROM suppliers WHERE is_active = 1",
    "market_prices": "SELECT * FROM market_prices ORDER BY date DESC",
    "production_plan": "SELECT * FROM production_plan ORDER BY month",
    "contracts": "SELECT * FROM contracts ORDER BY date_end",
    "inventory": """SELECT * FROM inventory
                    WHERE date = (SELECT MAX(date) FROM inventory)
                    ORDER BY plant, material_type""",
    "logistics": "SELECT * FROM logistics ORDER BY eta_date",
    "petroleum_coke": "SELECT * FROM petroleum_coke ORDER BY date DESC",
    "contract_pricing_formulas": "SELECT * FROM contract_pricing_formulas WHERE is_active = 1 ORDER BY supplier_id",
}


@router.get("/{table_name}")
def export_table(
    request: Request,
    table_name: str,
    format: str = Query("csv", pattern="^(csv|xlsx)$"),
    status: str | None = Query(None, description="Фильтр по статусу"),
    material_type: str | None = Query(None, description="Фильтр по типу материала"),
    supplier: str | None = Query(None, description="Фильтр по поставщику"),
):
    """Экспорт таблицы в CSV или Excel."""
    # Rate limit: 10 exports per minute per IP
    client_ip = request.client.host if request.client else "unknown"
    now = time.time()
    _export_hits[client_ip] = [t for t in _export_hits[client_ip] if now - t < 60]
    if len(_export_hits[client_ip]) >= 10:
        raise HTTPException(status_code=429, detail="Export rate limit exceeded (10/min)")
    _export_hits[client_ip].append(now)

    if table_name not in TABLES:
        return {"error": f"Unknown table: {table_name}. Available: {list(TABLES.keys())}"}

    base_query = TABLES[table_name]
    conditions = []
    params: list = []

    if status and ("status" in base_query.lower() or table_name in ("purchases", "petroleum_coke", "logistics")):
        if status:
            conditions.append("status = ?")
            params.append(status)

    if material_type and table_name == "inventory":
        conditions.append("material_type = ?")
        params.append(material_type)

    if supplier and table_name in ("purchases", "petroleum_coke"):
        conditions.append("supplier_name LIKE ?")
        params.append(f"%{supplier}%")

    query = base_query
    if conditions:
        # Insert WHERE or AND before ORDER BY
        if "WHERE" in query.upper():
            query += " AND " + " AND ".join(conditions)
        else:
            query += " WHERE " + " AND ".join(conditions)

    # Safety limit to prevent OOM on large tables
    if "LIMIT" not in query.upper():
        query += " LIMIT 100000"

    conn = get_connection()
    df = None
    try:
        df = pd.read_sql(query, conn, params=params)
    finally:
        conn.close()

    if df is None or df.empty:
        return {"error": "No data to export"}

    # Конвертируем NaN → пустая строка
    df = df.fillna("")

    filename = f"{table_name}_{date.today().isoformat()}"

    if format == "csv":
        content = df.to_csv(index=False, encoding="utf-8-sig")
        return StreamingResponse(
            io.StringIO(content),
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{filename}.csv"'},
        )

    # Excel
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=table_name[:31])
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}.xlsx"'},
    )
