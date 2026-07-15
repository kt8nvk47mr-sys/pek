"""Alerts service: проверка условий и генерация уведомлений.

Типы алертов:
- inventory_low: критический уровень склада (ниже safety stock)
- delivery_delayed: просроченная поставка
- price_deviation: отклонение цены >15% от рыночной
"""
from dataclasses import dataclass, asdict
from datetime import date, datetime

from .db import get_connection

SEVERITY_ORDER = {"critical": 0, "warning": 1, "info": 2}


@dataclass
class Alert:
    id: str
    type: str
    severity: str  # critical, warning, info
    title: str
    message: str
    created_at: str
    data: dict | None = None


def check_inventory_low() -> list[Alert]:
    """Проверить склады ниже safety stock."""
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


def check_delivery_delays() -> list[Alert]:
    """Проверить просроченные поставки."""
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


def check_price_deviations() -> list[Alert]:
    """Проверить отклонение цен от рыночных >15%."""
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


def get_all_alerts() -> list[dict]:
    """Получить все активные алерты, отсортированные по severity."""
    alerts = []
    alerts.extend(check_inventory_low())
    alerts.extend(check_delivery_delays())
    alerts.extend(check_price_deviations())

    alerts.sort(key=lambda a: SEVERITY_ORDER.get(a.severity, 99))
    return [asdict(a) for a in alerts]


def get_alerts_summary() -> dict:
    """Краткая сводка: количество по severity."""
    alerts = get_all_alerts()
    return {
        "total": len(alerts),
        "critical": sum(1 for a in alerts if a["severity"] == "critical"),
        "warning": sum(1 for a in alerts if a["severity"] == "warning"),
        "info": sum(1 for a in alerts if a["severity"] == "info"),
    }
