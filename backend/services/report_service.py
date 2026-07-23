"""Report generation service: PDF and scheduled reports."""
import logging
from datetime import datetime, timedelta
from typing import Any

logger = logging.getLogger("genbi.reports")


def generate_kpi_report(date_from: str | None = None, date_to: str | None = None) -> dict[str, Any]:
    """Generate KPI summary report data."""
    from .data_service import get_kpi_metrics, get_price_trend, get_supplier_comparison

    kpi = get_kpi_metrics(date_from=date_from, date_to=date_to)
    trend = get_price_trend(months=6)
    suppliers = get_supplier_comparison()

    return {
        "type": "kpi",
        "title": "KPI Отчёт",
        "generated_at": datetime.now().isoformat(),
        "period": {"from": date_from, "to": date_to},
        "metrics": kpi,
        "price_trend": trend,
        "supplier_comparison": suppliers[:10],
    }


def generate_procurement_report(date_from: str | None = None, date_to: str | None = None) -> dict[str, Any]:
    """Generate procurement summary report."""
    import sqlite3
    from .db import DB_PATH

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    query = "SELECT * FROM purchases"
    params: list = []
    conditions: list[str] = []

    if date_from:
        conditions.append("date >= ?")
        params.append(date_from)
    if date_to:
        conditions.append("date <= ?")
        params.append(date_to)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    rows = conn.execute(query, params).fetchall()
    conn.close()

    total_volume = sum(r["volume_tons"] for r in rows)
    total_cost = sum(r["total_cost"] for r in rows)
    avg_price = total_cost / total_volume if total_volume else 0

    return {
        "type": "procurement",
        "title": "Отчёт по закупкам",
        "generated_at": datetime.now().isoformat(),
        "period": {"from": date_from, "to": date_to},
        "summary": {
            "total_purchases": len(rows),
            "total_volume_tons": round(total_volume, 2),
            "total_cost_rub": round(total_cost, 2),
            "avg_price_per_ton": round(avg_price, 2),
        },
        "items": [dict(r) for r in rows[:100]],
    }


def generate_quality_report(date_from: str | None = None, date_to: str | None = None) -> dict[str, Any]:
    """Generate quality analysis report."""
    import sqlite3
    from .db import DB_PATH

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    query = """
        SELECT q.*, p.supplier_name, p.material_grade
        FROM quality q
        JOIN purchases p ON q.purchase_id = p.purchase_id
    """
    params: list = []
    conditions: list[str] = []

    if date_from:
        conditions.append("q.analysis_date >= ?")
        params.append(date_from)
    if date_to:
        conditions.append("q.analysis_date <= ?")
        params.append(date_to)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    rows = conn.execute(query, params).fetchall()
    conn.close()

    total = len(rows)
    passed = sum(1 for r in rows if r["pass_tu"] == 1)
    failed = total - passed
    pass_rate = (passed / total * 100) if total else 0

    return {
        "type": "quality",
        "title": "Отчёт по качеству",
        "generated_at": datetime.now().isoformat(),
        "period": {"from": date_from, "to": date_to},
        "summary": {
            "total_analyses": total,
            "passed_tu": passed,
            "failed_tu": failed,
            "pass_rate_pct": round(pass_rate, 1),
        },
        "items": [dict(r) for r in rows[:100]],
    }


REPORT_GENERATORS = {
    "kpi": generate_kpi_report,
    "procurement": generate_procurement_report,
    "quality": generate_quality_report,
}


def generate_report(report_type: str, date_from: str | None = None, date_to: str | None = None) -> dict[str, Any]:
    """Generate a report by type."""
    generator = REPORT_GENERATORS.get(report_type)
    if not generator:
        raise ValueError(f"Unknown report type: {report_type}. Available: {list(REPORT_GENERATORS.keys())}")
    return generator(date_from=date_from, date_to=date_to)
