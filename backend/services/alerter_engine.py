"""Automated alert engine for procurement monitoring."""
import sqlite3
from datetime import datetime

ALERT_RULES = [
    {
        "name": "delivery_overdue",
        "query": "SELECT COUNT(*) FROM logistics WHERE deviation_days > 0",
        "threshold": 1,
        "severity": "high",
        "message": "Есть просроченные поставки",
        "channel": "email+app",
    },
    {
        "name": "low_stock",
        "query": "SELECT COUNT(*) FROM inventory WHERE volume_tons < 100",
        "threshold": 1,
        "severity": "critical",
        "message": "Дефицит на складе",
        "channel": "email+app",
    },
    {
        "name": "quality_fail",
        "query": "SELECT COUNT(*) FROM quality WHERE pass_tu = 0",
        "threshold": 1,
        "severity": "high",
        "message": "Брак по качеству",
        "channel": "app",
    },
    {
        "name": "contract_expiring",
        "query": "SELECT COUNT(*) FROM contracts WHERE date_end BETWEEN date('now') AND date('now', '+30 days')",
        "threshold": 1,
        "severity": "medium",
        "message": "Контракты истекают в ближайшие 30 дней",
        "channel": "email",
    },
    {
        "name": "budget_overrun",
        "query": "SELECT COUNT(*) FROM budget_plan WHERE spent > planned * 1.1",
        "threshold": 1,
        "severity": "high",
        "message": "Превышение бюджета >10%",
        "channel": "email",
    },
]

def check_alerts(db_path: str = "pitch_bi.db") -> list[dict]:
    conn = sqlite3.connect(db_path)
    alerts = []
    for rule in ALERT_RULES:
        try:
            count = conn.execute(rule["query"]).fetchone()[0]
            if count >= rule["threshold"]:
                alerts.append({
                    "rule": rule["name"],
                    "severity": rule["severity"],
                    "message": rule["message"],
                    "count": count,
                    "channel": rule["channel"],
                    "checked_at": datetime.now().isoformat(),
                })
        except Exception as e:
            alerts.append({
                "rule": rule["name"],
                "severity": "error",
                "message": f"Ошибка проверки: {e}",
                "channel": "app",
            })
    conn.close()
    return alerts
