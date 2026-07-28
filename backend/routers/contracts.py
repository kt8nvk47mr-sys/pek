"""Contracts router: контракты с поставщиками."""
import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Query

from ..routers.auth import current_user_if_required
from ..services.db import get_conn
from ..services.data_service import df_to_records

router = APIRouter(dependencies=[Depends(current_user_if_required)])


@router.get("/")
def list_contracts(
    limit: int = Query(100, le=500),
    offset: int = Query(0, ge=0),
    status: str | None = None,
    supplier: str | None = None,
):
    """Список контрактов с фильтрами."""
    conditions = []
    params = []
    if status:
        conditions.append("status = ?")
        params.append(status)
    if supplier:
        conditions.append("supplier_id LIKE ?")
        params.append(f"%{supplier}%")
    where = " WHERE " + " AND ".join(conditions) if conditions else ""

    with get_conn() as conn:
        import pandas as pd
        df = pd.read_sql(
            f"SELECT * FROM contracts {where} ORDER BY date_end DESC LIMIT ? OFFSET ?",
            conn, params=params + [limit, offset],
        )
        count = conn.execute(f"SELECT COUNT(*) FROM contracts {where}", params).fetchone()[0]
    return {"contracts": df_to_records(df), "total": count}


@router.get("/{contract_id}")
def get_contract(contract_id: str):
    """Один контракт по ID."""
    with get_conn() as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM contracts WHERE contract_id = ?", (contract_id,)
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Contract not found")
    return dict(row)
