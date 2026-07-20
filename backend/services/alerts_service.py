"""Alerts service: проверка условий и генерация уведомлений.

Типы алертов:
- inventory_low: критический уровень склада (ниже safety stock)
- delivery_delayed: просроченная поставка
- price_deviation: отклонение цены >15% от рыночной
"""
import threading
from dataclasses import dataclass, asdict
from datetime import datetime

from .db import get_connection

SEVERITY_ORDER = {"critical": 0, "warning": 1, "info": 2}


_alert_states_initialized = False
_init_lock = threading.Lock()


def _ensure_alert_states_table():
    global _alert_states_initialized
    with _init_lock:
        if _alert_states_initialized:
            return
        conn = get_connection()
        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS alert_states (
                    alert_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL DEFAULT 'active',
                    acknowledged_at TEXT,
                    dismissed_at TEXT
                )
            """)
            conn.commit()
        finally:
            conn.close()
        _alert_states_initialized = True


def acknowledge_alert(alert_id: str) -> dict:
    _ensure_alert_states_table()
    conn = get_connection()
    try:
        conn.execute("""
            INSERT OR REPLACE INTO alert_states (alert_id, status, acknowledged_at)
            VALUES (?, 'acknowledged', ?)
        """, (alert_id, datetime.now().isoformat()))
        conn.commit()
    finally:
        conn.close()
    return {"alert_id": alert_id, "status": "acknowledged"}


def dismiss_alert(alert_id: str) -> dict:
    _ensure_alert_states_table()
    conn = get_connection()
    try:
        conn.execute("""
            INSERT OR REPLACE INTO alert_states (alert_id, status, dismissed_at)
            VALUES (?, 'dismissed', ?)
        """, (alert_id, datetime.now().isoformat()))
        conn.commit()
    finally:
        conn.close()
    return {"alert_id": alert_id, "status": "dismissed"}


def get_alert_states(conn=None) -> dict[str, str]:
    _ensure_alert_states_table()
    own_conn = conn is None
    if own_conn:
        conn = get_connection()
    try:
        rows = conn.execute("SELECT alert_id, status FROM alert_states").fetchall()
    finally:
        if own_conn:
            conn.close()
    return {r[0]: r[1] for r in rows}


@dataclass
class Alert:
    id: str
    type: str
    severity: str  # critical, warning, info
    title: str
    message: str
    created_at: str
    data: dict | None = None


def check_inventory_low(conn=None) -> list[Alert]:
    """Проверить склады ниже safety stock."""
    own_conn = conn is None
    if own_conn:
        conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT plant, warehouse, material_type, material_grade,
                   volume_tons, min_safety_stock_tons
            FROM inventory
            WHERE date = (SELECT MAX(date) FROM inventory)
              AND volume_tons < min_safety_stock_tons
        """).fetchall()
    finally:
        if own_conn:
            conn.close()

    alerts = []
    for r in rows:
        plant, warehouse, mat_type, grade, volume, safety = r
        deficit = safety - volume
        alerts.append(Alert(
            id=f"inv-low-{plant}-{warehouse}",
            type="inventory_low",
            severity="critical" if volume < safety * 0.5 else "warning",
            title=f"Низкий уровень: {mat_type} на {plant}",
            message=f"{warehouse}: {volume:.0f} т (мин. {safety:.0f} т). Дефицит {deficit:.0f} т.",
            created_at=datetime.now().isoformat(),
            data={"plant": plant, "warehouse": warehouse, "material_type": mat_type,
                  "volume": volume, "safety_stock": safety, "deficit": deficit},
        ))
    return alerts


def check_delivery_delays(conn=None) -> list[Alert]:
    """Проверить просроченные поставки."""
    own_conn = conn is None
    if own_conn:
        conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT l.purchase_id, l.current_status, l.eta_date,
                   l.deviation_days, l.deviation_reason,
                   p.supplier_name, p.volume_tons
            FROM logistics l
            JOIN purchases p ON l.purchase_id = p.purchase_id
            WHERE l.current_status = 'delayed'
               OR (l.deviation_days > 0 AND l.current_status != 'arrived')
        """).fetchall()
    finally:
        if own_conn:
            conn.close()

    alerts = []
    for r in rows:
        pid, status, eta, dev_days, reason, supplier, volume = r
        alerts.append(Alert(
            id=f"delay-{pid}",
            type="delivery_delayed",
            severity="critical" if (dev_days or 0) > 7 else "warning",
            title=f"Задержка: {pid}",
            message=f"{supplier}, {volume:.0f} т: +{dev_days} дн. {reason or ''}".strip(),
            created_at=datetime.now().isoformat(),
            data={"purchase_id": pid, "supplier": supplier, "volume": volume,
                  "deviation_days": dev_days, "reason": reason, "eta": eta},
        ))
    return alerts


def check_price_deviations(conn=None) -> list[Alert]:
    """Проверить отклонение цен от рыночных >15%."""
    own_conn = conn is None
    if own_conn:
        conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT strftime('%Y-%m', p.date) AS month,
                   p.supplier_name,
                   AVG(p.price_per_ton) AS our_price,
                   AVG(mp.price_rub_per_ton) AS market_price
            FROM purchases p
            LEFT JOIN market_prices mp
                ON strftime('%Y-%m', p.date) = strftime('%Y-%m', mp.date)
                AND mp.region = 'Россия'
            WHERE p.status = 'delivered' AND p.currency = 'RUB'
              AND mp.price_rub_per_ton IS NOT NULL
            GROUP BY month, p.supplier_name
            HAVING ABS(AVG(p.price_per_ton) - AVG(mp.price_rub_per_ton))
                   / AVG(mp.price_rub_per_ton) > 0.15
            ORDER BY month DESC
            LIMIT 10
        """).fetchall()
    finally:
        if own_conn:
            conn.close()

    alerts = []
    for r in rows:
        month, supplier, our_price, market_price = r
        diff_pct = (our_price - market_price) / market_price * 100
        alerts.append(Alert(
            id=f"price-dev-{month}-{supplier}",
            type="price_deviation",
            severity="warning",
            title=f"Отклонение цены: {supplier}",
            message=f"{month}: {our_price:.0f} ₽/т vs рынок {market_price:.0f} ₽/т ({diff_pct:+.1f}%)",
            created_at=datetime.now().isoformat(),
            data={"month": month, "supplier": supplier,
                  "our_price": our_price, "market_price": market_price,
                  "diff_pct": round(diff_pct, 1)},
        ))
    return alerts


def get_all_alerts(include_dismissed: bool = False) -> list[dict]:
    """Получить все активные алерты, отсортированные по severity."""
    conn = get_connection()
    try:
        alerts = []
        alerts.extend(check_inventory_low(conn))
        alerts.extend(check_delivery_delays(conn))
        alerts.extend(check_price_deviations(conn))
        states = get_alert_states(conn)
    finally:
        conn.close()

    result = []
    for a in alerts:
        d = asdict(a)
        state = states.get(a.id, "active")
        d["status"] = state
        if not include_dismissed and state == "dismissed":
            continue
        result.append(d)

    result.sort(key=lambda a: SEVERITY_ORDER.get(a.get("severity", ""), 99))
    return result


def get_alerts_summary() -> dict:
    """Краткая сводка: количество по severity."""
    alerts = get_all_alerts()
    return {
        "total": len(alerts),
        "critical": sum(1 for a in alerts if a["severity"] == "critical"),
        "warning": sum(1 for a in alerts if a["severity"] == "warning"),
        "info": sum(1 for a in alerts if a["severity"] == "info"),
    }
