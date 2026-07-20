"""Export router: генерация CSV/Excel файлов."""
import io
import time
from collections import defaultdict
from datetime import date

import pandas as pd
from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import StreamingResponse

from ..services.data_service import get_connection

_export_hits: dict[str, list[float]] = defaultdict(list)

router = APIRouter()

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
