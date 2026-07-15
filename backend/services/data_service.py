"""Data service: CRUD операции и аналитические запросы."""
import math

import pandas as pd

from .db import get_connection

TABLES = [
    "purchases", "quality", "suppliers", "market_prices",
    "production_plan", "contracts", "inventory", "logistics",
    "budget_plan", "petroleum_coke", "contract_pricing_formulas",
]


def df_to_records(df: pd.DataFrame) -> list[dict]:
    """Конвертировать DataFrame в list dict, заменяя NaN на None."""
    records = df.to_dict(orient="records")
    for row in records:
        for k, v in row.items():
            if isinstance(v, float) and math.isnan(v):
                row[k] = None
    return records


def get_schema_description() -> str:
    """Получить описание схемы БД для LLM."""
    conn = get_connection()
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

    conn.close()
    return "\n".join(lines)


def run_query(sql: str) -> pd.DataFrame | None:
    """Выполнить SQL и вернуть DataFrame."""
    conn = get_connection()
    try:
        df = pd.read_sql(sql, conn)
        return df
    except Exception as e:
        print(f"SQL error: {e}")
        return None
    finally:
        conn.close()


# === KPI ===
def get_kpi_metrics() -> dict:
    conn = get_connection()
    try:
        df = pd.read_sql("""
            SELECT
                COUNT(*) as total_purchases,
                COALESCE(SUM(volume_tons), 0) as total_volume,
                COALESCE(ROUND(AVG(price_per_ton), 0), 0) as avg_price,
                COALESCE(
                    SUM(CASE WHEN q.pass_tu = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
                    0
                ) as fail_rate
            FROM purchases p
            LEFT JOIN quality q ON p.purchase_id = q.purchase_id
            WHERE p.status = 'delivered'
        """, conn)
        return df.iloc[0].to_dict()
    finally:
        conn.close()


# === Purchases ===
def get_purchases(
    limit: int = 100, offset: int = 0,
    status: str | None = None, supplier: str | None = None,
    date_from: str | None = None, date_to: str | None = None,
    search: str | None = None,
) -> list[dict]:
    conn = get_connection()
    try:
        where, params = _build_purchase_filters(status, supplier, date_from, date_to, search)
        df = pd.read_sql(
            f"SELECT * FROM purchases {where} ORDER BY date DESC LIMIT ? OFFSET ?",
            conn, params=params + [limit, offset],
        )
        return df_to_records(df)
    finally:
        conn.close()


def count_purchases(
    status: str | None = None, supplier: str | None = None,
    date_from: str | None = None, date_to: str | None = None,
    search: str | None = None,
) -> int:
    conn = get_connection()
    try:
        where, params = _build_purchase_filters(status, supplier, date_from, date_to, search)
        return conn.execute(f"SELECT COUNT(*) FROM purchases {where}", params).fetchone()[0]
    finally:
        conn.close()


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
    conn = get_connection()
    try:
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
    finally:
        conn.close()


# === Quality ===
def get_quality(limit: int = 100, offset: int = 0) -> list[dict]:
    conn = get_connection()
    try:
        df = pd.read_sql(
            f"SELECT * FROM quality ORDER BY analysis_date DESC LIMIT {limit} OFFSET {offset}",
            conn,
        )
        return df_to_records(df)
    finally:
        conn.close()


def count_quality() -> int:
    conn = get_connection()
    try:
        return conn.execute("SELECT COUNT(*) FROM quality").fetchone()[0]
    finally:
        conn.close()


# === Suppliers ===
def get_suppliers() -> list[dict]:
    conn = get_connection()
    try:
        df = pd.read_sql("SELECT * FROM suppliers WHERE is_active = 1", conn)
        return df_to_records(df)
    finally:
        conn.close()


# === Inventory ===
def get_inventory(
    limit: int = 100, offset: int = 0,
    material_type: str | None = None, plant: str | None = None,
    search: str | None = None,
) -> list[dict]:
    conn = get_connection()
    try:
        where, params = _build_inventory_filters(material_type, plant, search)
        df = pd.read_sql(
            f"SELECT * FROM inventory {where} ORDER BY plant, material_type LIMIT ? OFFSET ?",
            conn, params=params + [limit, offset],
        )
        return df_to_records(df)
    finally:
        conn.close()


def count_inventory(
    material_type: str | None = None, plant: str | None = None,
    search: str | None = None,
) -> int:
    conn = get_connection()
    try:
        where, params = _build_inventory_filters(material_type, plant, search)
        return conn.execute(f"SELECT COUNT(*) FROM inventory {where}", params).fetchone()[0]
    finally:
        conn.close()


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
    conn = get_connection()
    try:
        where, params = _build_logistics_filters(status, transporter, date_from, date_to, search)
        df = pd.read_sql(
            f"SELECT * FROM logistics{where} ORDER BY eta_date LIMIT ? OFFSET ?",
            conn, params=params + [limit, offset],
        )
        return df_to_records(df)
    finally:
        conn.close()


def count_logistics(
    status: str | None = None, transporter: str | None = None,
    date_from: str | None = None, date_to: str | None = None,
    search: str | None = None,
) -> int:
    conn = get_connection()
    try:
        where, params = _build_logistics_filters(status, transporter, date_from, date_to, search)
        return conn.execute(f"SELECT COUNT(*) FROM logistics{where}", params).fetchone()[0]
    finally:
        conn.close()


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
    conn = get_connection()
    try:
        df = pd.read_sql(
            f"""SELECT
                    strftime('%Y-%m', date) AS month,
                    ROUND(AVG(price_per_ton), 0) AS avg_price,
                    MIN(price_per_ton) AS min_price,
                    MAX(price_per_ton) AS max_price,
                    COUNT(*) AS purchases_count
                FROM purchases
                WHERE date >= DATE('now', '-{months} months')
                  AND status = 'delivered'
                  AND currency = 'RUB'
                GROUP BY month
                ORDER BY month""",
            conn,
        )
        return df_to_records(df)
    finally:
        conn.close()


# === Supplier comparison ===
def get_supplier_comparison() -> list[dict]:
    conn = get_connection()
    try:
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
    finally:
        conn.close()


# === Market comparison ===
def get_market_comparison() -> list[dict]:
    conn = get_connection()
    try:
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
    finally:
        conn.close()


# === Petroleum Coke ===
def get_petroleum_coke(limit: int = 100, offset: int = 0) -> list[dict]:
    conn = get_connection()
    try:
        df = pd.read_sql(
            f"SELECT * FROM petroleum_coke ORDER BY date DESC LIMIT {limit} OFFSET {offset}",
            conn,
        )
        return df_to_records(df)
    finally:
        conn.close()


def count_petroleum_coke() -> int:
    conn = get_connection()
    try:
        return conn.execute("SELECT COUNT(*) FROM petroleum_coke").fetchone()[0]
    finally:
        conn.close()


def get_coke_summary() -> dict:
    conn = get_connection()
    try:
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
    finally:
        conn.close()
