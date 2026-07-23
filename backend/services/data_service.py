"""Data service: CRUD операции и аналитические запросы."""
import logging
import math
import re
import sqlite3

import pandas as pd

from .db import get_connection, get_conn
from .cache import cached

TABLES = [
    "purchases", "quality", "suppliers", "market_prices",
    "production_plan", "contracts", "inventory", "logistics",
    "budget_plan", "petroleum_coke", "contract_pricing_formulas",
]


def _clean(val):
    """Заменить NaN/inf на None для JSON-сериализации."""
    if isinstance(val, float) and (math.isnan(val) or math.isinf(val)):
        return None
    return val


def df_to_records(df: pd.DataFrame) -> list[dict]:
    """Конвертировать DataFrame в list dict, заменяя NaN на None."""
    return [{k: _clean(v) for k, v in row.items()} for row in df.to_dict(orient="records")]


@cached(ttl=60)
def get_schema_description() -> str:
    """Получить описание схемы БД для LLM."""
    conn = get_connection()
    try:
        lines = ["Доступные таблицы и их колонки:\n"]

        for name in TABLES:
            try:
                cursor = conn.cursor()
                cursor.execute(f"SELECT * FROM {name} LIMIT 1")
                cols = [desc[0] for desc in cursor.description]
                cursor.execute(f"SELECT COUNT(*) FROM {name}")
                count = cursor.fetchone()[0]
                lines.append(f"**{name}** ({count} записей):")
                for col in cols:
                    lines.append(f"  - {col}")
                lines.append("")
            except sqlite3.OperationalError:
                continue

        return "\n".join(lines)
    finally:
        conn.close()


_FORBIDDEN_SQL = re.compile(
    r"\b(DROP|DELETE|UPDATE|INSERT|ALTER|CREATE|TRUNCATE|GRANT|REVOKE|ATTACH|DETACH|EXECUTE|PRAGMA)\b",
    re.IGNORECASE,
)

DEFAULT_LIMIT = 100000


def run_query(sql: str) -> pd.DataFrame | None:
    """Выполнить SQL и вернуть DataFrame. Только SELECT."""
    stripped = sql.strip()
    if not stripped.upper().startswith("SELECT"):
        raise ValueError("Only SELECT queries allowed")
    m = _FORBIDDEN_SQL.search(stripped)
    if m:
        raise ValueError(f"Forbidden keyword: {m.group(1).upper()}")
    # Auto-add LIMIT if missing
    sql_upper = stripped.upper()
    if "LIMIT" not in sql_upper:
        sql = stripped.rstrip(';') + f' LIMIT {DEFAULT_LIMIT}'
    try:
        with get_conn() as conn:
            df = pd.read_sql(sql, conn)
            return df
    except Exception as e:
        logging.warning("SQL error: %s", e)
        return None


# === KPI ===
def get_kpi_metrics(
    date_from: str | None = None,
    date_to: str | None = None,
    plant: str | None = None,
) -> dict:
    conditions = ["p.status = 'delivered'"]
    params: list = []
    if date_from:
        conditions.append("p.date >= ?")
        params.append(date_from)
    if date_to:
        conditions.append("p.date <= ?")
        params.append(date_to)
    if plant:
        conditions.append("p.plant = ?")
        params.append(plant)
    where = " WHERE " + " AND ".join(conditions)

    with get_conn() as conn:
        df = pd.read_sql(f"""
            SELECT
                COUNT(*) as total_purchases,
                COALESCE(SUM(p.volume_tons), 0) as total_volume,
                COALESCE(ROUND(AVG(p.price_per_ton), 0), 0) as avg_price,
                COALESCE(
                    SUM(CASE WHEN q.pass_tu = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
                    0
                ) as fail_rate
            FROM purchases p
            LEFT JOIN quality q ON p.purchase_id = q.purchase_id
            {where}
        """, conn, params=params)
        return df.iloc[0].to_dict()


# === Purchases ===
def get_purchases(
    limit: int = 100, offset: int = 0,
    status: str | None = None, supplier: str | None = None,
    date_from: str | None = None, date_to: str | None = None,
    search: str | None = None,
) -> list[dict]:
    with get_conn() as conn:
        where, params = _build_purchase_filters(status, supplier, date_from, date_to, search)
        df = pd.read_sql(
            f"SELECT * FROM purchases {where} ORDER BY date DESC LIMIT ? OFFSET ?",
            conn, params=params + [limit, offset],
        )
        return df_to_records(df)


def count_purchases(
    status: str | None = None, supplier: str | None = None,
    date_from: str | None = None, date_to: str | None = None,
    search: str | None = None,
) -> int:
    with get_conn() as conn:
        where, params = _build_purchase_filters(status, supplier, date_from, date_to, search)
        return conn.execute(f"SELECT COUNT(*) FROM purchases {where}", params).fetchone()[0]


def _build_purchase_filters(
    status: str | None, supplier: str | None,
    date_from: str | None, date_to: str | None,
    search: str | None,
) -> tuple[str, list]:
    conditions: list[str] = []
    params: list = []
    if status:
        conditions.append("status = ?")
        params.append(status)
    if supplier:
        conditions.append("supplier_name LIKE ?")
        params.append(f"%{supplier}%")
    if date_from:
        conditions.append("date >= ?")
        params.append(date_from)
    if date_to:
        conditions.append("date <= ?")
        params.append(date_to)
    if search:
        conditions.append("(supplier_name LIKE ? OR purchase_id LIKE ? OR notes LIKE ?)")
        params.extend([f"%{search}%"] * 3)
    where = " WHERE " + " AND ".join(conditions) if conditions else ""
    return where, params


def get_purchases_summary() -> dict:
    with get_conn() as conn:
        df = pd.read_sql("""
            SELECT
                COUNT(*) as total_purchases,
                COALESCE(SUM(volume_tons), 0) as total_volume_tons,
                COALESCE(SUM(total_cost), 0) as total_cost,
                COALESCE(ROUND(AVG(price_per_ton), 0), 0) as avg_price_per_ton
            FROM purchases
            WHERE status = 'delivered'
        """, conn)
        return df.iloc[0].to_dict()


# === Quality ===
def get_quality(limit: int = 100, offset: int = 0, pass_tu: int | None = None) -> list[dict]:
    conditions = []
    params: list = []
    if pass_tu is not None:
        conditions.append("pass_tu = ?")
        params.append(pass_tu)
    where = " WHERE " + " AND ".join(conditions) if conditions else ""

    with get_conn() as conn:
        df = pd.read_sql(
            f"SELECT * FROM quality {where} ORDER BY analysis_date DESC LIMIT ? OFFSET ?",
            conn, params=params + [limit, offset],
        )
        return df_to_records(df)


def count_quality(pass_tu: int | None = None) -> int:
    conditions = []
    params: list = []
    if pass_tu is not None:
        conditions.append("pass_tu = ?")
        params.append(pass_tu)
    where = " WHERE " + " AND ".join(conditions) if conditions else ""

    with get_conn() as conn:
        return conn.execute(f"SELECT COUNT(*) FROM quality {where}", params).fetchone()[0]


# === Suppliers ===
def get_suppliers() -> list[dict]:
    with get_conn() as conn:
        df = pd.read_sql("SELECT * FROM suppliers WHERE is_active = 1", conn)
        return df_to_records(df)


# === Inventory ===
def get_inventory(
    limit: int = 100, offset: int = 0,
    material_type: str | None = None, plant: str | None = None,
    search: str | None = None,
) -> list[dict]:
    with get_conn() as conn:
        where, params = _build_inventory_filters(material_type, plant, search)
        df = pd.read_sql(
            f"SELECT * FROM inventory {where} ORDER BY plant, material_type LIMIT ? OFFSET ?",
            conn, params=params + [limit, offset],
        )
        return df_to_records(df)


def count_inventory(
    material_type: str | None = None, plant: str | None = None,
    search: str | None = None,
) -> int:
    with get_conn() as conn:
        where, params = _build_inventory_filters(material_type, plant, search)
        return conn.execute(f"SELECT COUNT(*) FROM inventory {where}", params).fetchone()[0]


def _build_inventory_filters(
    material_type: str | None, plant: str | None, search: str | None,
) -> tuple[str, list]:
    conditions = ["date = (SELECT MAX(date) FROM inventory)"]
    params: list = []
    if material_type:
        conditions.append("material_type = ?")
        params.append(material_type)
    if plant:
        conditions.append("plant = ?")
        params.append(plant)
    if search:
        conditions.append("(plant LIKE ? OR warehouse LIKE ? OR material_grade LIKE ?)")
        params.extend([f"%{search}%"] * 3)
    return " WHERE " + " AND ".join(conditions), params


# === Logistics ===
def get_logistics(
    status: str | None = None, limit: int = 100, offset: int = 0,
    transporter: str | None = None,
    date_from: str | None = None, date_to: str | None = None,
    search: str | None = None,
) -> list[dict]:
    with get_conn() as conn:
        where, params = _build_logistics_filters(status, transporter, date_from, date_to, search)
        df = pd.read_sql(
            f"SELECT * FROM logistics{where} ORDER BY eta_date LIMIT ? OFFSET ?",
            conn, params=params + [limit, offset],
        )
        return df_to_records(df)


def count_logistics(
    status: str | None = None, transporter: str | None = None,
    date_from: str | None = None, date_to: str | None = None,
    search: str | None = None,
) -> int:
    with get_conn() as conn:
        where, params = _build_logistics_filters(status, transporter, date_from, date_to, search)
        return conn.execute(f"SELECT COUNT(*) FROM logistics{where}", params).fetchone()[0]


def count_logistics_by_status() -> dict[str, int]:
    """Количество записей по каждому статусу (без фильтров)."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT current_status, COUNT(*) FROM logistics GROUP BY current_status"
        ).fetchall()
        return {row[0]: row[1] for row in rows}


def _build_logistics_filters(
    status: str | None, transporter: str | None,
    date_from: str | None, date_to: str | None,
    search: str | None,
) -> tuple[str, list]:
    conditions: list[str] = []
    params: list = []
    if status:
        conditions.append("current_status = ?")
        params.append(status)
    if transporter:
        conditions.append("transporter LIKE ?")
        params.append(f"%{transporter}%")
    if date_from:
        conditions.append("eta_date >= ?")
        params.append(date_from)
    if date_to:
        conditions.append("eta_date <= ?")
        params.append(date_to)
    if search:
        conditions.append("(purchase_id LIKE ? OR transporter LIKE ? OR deviation_reason LIKE ?)")
        params.extend([f"%{search}%"] * 3)
    where = " WHERE " + " AND ".join(conditions) if conditions else ""
    return where, params


# === Trend data ===
def get_price_trend(months: int = 12) -> list[dict]:
    with get_conn() as conn:
        df = pd.read_sql(
            """SELECT
                    strftime('%Y-%m', date) AS month,
                    ROUND(AVG(price_per_ton), 0) AS avg_price,
                    MIN(price_per_ton) AS min_price,
                    MAX(price_per_ton) AS max_price,
                    COUNT(*) AS purchases_count
                FROM purchases
                WHERE date >= DATE('now', '-' || ? || ' months')
                  AND status = 'delivered'
                  AND currency = 'RUB'
                GROUP BY month
                ORDER BY month""",
            conn, params=[months],
        )
        return df_to_records(df)


# === Supplier comparison ===
@cached(ttl=60)
def get_supplier_comparison() -> list[dict]:
    with get_conn() as conn:
        df = pd.read_sql("""
            SELECT
                p.supplier_name,
                COUNT(*) AS deliveries,
                SUM(p.volume_tons) AS total_volume,
                ROUND(AVG(p.price_per_ton), 0) AS avg_price,
                ROUND(
                    SUM(CASE WHEN q.pass_tu = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
                    1
                ) AS pass_rate_pct
            FROM purchases p
            LEFT JOIN quality q ON p.purchase_id = q.purchase_id
            WHERE p.status = 'delivered'
            GROUP BY p.supplier_name
            ORDER BY total_volume DESC
        """, conn)
        return df_to_records(df)


# === Market comparison ===
def get_market_comparison() -> list[dict]:
    with get_conn() as conn:
        df = pd.read_sql("""
            SELECT
                strftime('%Y-%m', p.date) AS month,
                ROUND(AVG(p.price_per_ton), 0) AS our_price,
                ROUND(AVG(mp.price_rub_per_ton), 0) AS market_price,
                ROUND(AVG(p.price_per_ton) - AVG(mp.price_rub_per_ton), 0) AS diff_rub
            FROM purchases p
            LEFT JOIN market_prices mp
                ON strftime('%Y-%m', p.date) = strftime('%Y-%m', mp.date)
                AND mp.region = 'Россия'
            WHERE p.status = 'delivered' AND p.currency = 'RUB'
            GROUP BY month
            ORDER BY month
        """, conn)
        return df_to_records(df)


# === Petroleum Coke ===
def get_petroleum_coke(limit: int = 100, offset: int = 0) -> list[dict]:
    with get_conn() as conn:
        df = pd.read_sql(
            "SELECT * FROM petroleum_coke ORDER BY date DESC LIMIT ? OFFSET ?",
            conn, params=[limit, offset],
        )
        return df_to_records(df)


def count_petroleum_coke() -> int:
    with get_conn() as conn:
        return conn.execute("SELECT COUNT(*) FROM petroleum_coke").fetchone()[0]


def get_coke_summary() -> dict:
    with get_conn() as conn:
        df = pd.read_sql("""
            SELECT
                COUNT(*) as total_purchases,
                COALESCE(SUM(volume_tons), 0) as total_volume_tons,
                COALESCE(ROUND(AVG(price_per_ton), 2), 0) as avg_price_usd,
                SUM(CASE WHEN coke_type = 'sponge' THEN 1 ELSE 0 END) as sponge_count,
                SUM(CASE WHEN coke_type = 'needle' THEN 1 ELSE 0 END) as needle_count,
                SUM(CASE WHEN coke_type = 'fuel' THEN 1 ELSE 0 END) as fuel_count
            FROM petroleum_coke
            WHERE status = 'delivered'
        """, conn)
        return df.iloc[0].to_dict()


# === V4: Sparkline — тренд остатков по складам ===
def get_inventory_sparkline() -> list[dict]:
    """Объём по складам по датам снимков (последние 12 снимков)."""
    with get_conn() as conn:
        df = pd.read_sql("""
            SELECT
                plant, warehouse, material_type, material_grade,
                date, volume_tons
            FROM inventory
            WHERE date IN (SELECT DISTINCT date FROM inventory ORDER BY date DESC LIMIT 12)
            ORDER BY plant, warehouse, date
        """, conn)
    if df.empty:
        return []
    return df_to_records(df)


# === V1: Heatmap — сезонные закупки по месяцам и площадкам ===
def get_material_summary(material_grade: str, date_from: str, date_to: str) -> dict:
    """Get summary stats for a material grade."""
    with get_conn() as conn:
        df = pd.read_sql(
            """SELECT
                material_grade,
                COUNT(*) as purchase_count,
                SUM(total_cost) as total_spent,
                ROUND(AVG(price_per_ton), 2) as avg_price,
                MIN(price_per_ton) as min_price,
                MAX(price_per_ton) as max_price
            FROM purchases
            WHERE material_grade = ? AND date BETWEEN ? AND ?
            GROUP BY material_grade""",
            conn, params=(material_grade, date_from, date_to),
        )
        if df.empty:
            return {}
        return df.iloc[0].to_dict()


# === V1: Heatmap — сезонные закупки по месяцам и площадкам ===
def get_seasonal_heatmap() -> list[dict]:
    """Суммарные закупки по месяцам и площадкам за последний год."""
    with get_conn() as conn:
        df = pd.read_sql("""
            SELECT
                strftime('%Y-%m', date) AS month,
                plant,
                ROUND(SUM(volume_tons), 1) AS volume_tons,
                COUNT(*) AS purchases_count
            FROM purchases
            WHERE date >= DATE('now', '-12 months')
              AND status = 'delivered'
            GROUP BY month, plant
            ORDER BY month, plant
        """, conn)
    return df_to_records(df)
