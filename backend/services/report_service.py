"""Report generation service: PDF, Excel, and scheduled reports."""
import io
import logging
import os
import sqlite3
import tempfile
from datetime import datetime, timedelta
from typing import Any

logger = logging.getLogger("genbi.reports")


# ---------------------------------------------------------------------------
# PDF generation via reportlab
# ---------------------------------------------------------------------------

def generate_pdf_report(data: dict, title: str, output_path: str) -> str:
    """Generate a simple PDF report from a data dict.

    Each top-level key is rendered as a section heading; scalars and short
    lists are rendered inline, DataFrames / list-of-dict get a simple table.
    Returns the output_path on success, raises on missing reportlab.
    """
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.units import mm
        from reportlab.pdfgen import canvas as rl_canvas
    except ImportError:
        raise ImportError("reportlab not installed. Run: pip install reportlab")

    try:
        import pandas as pd
    except ImportError:
        pd = None  # type: ignore

    c = rl_canvas.Canvas(output_path, pagesize=A4)
    width, height = A4
    margin_x = 40
    y = height - 50

    def _new_page():
        nonlocal y
        c.showPage()
        y = height - 50

    def _check_space(needed: int = 30):
        nonlocal y
        if y < margin_x + needed:
            _new_page()

    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(margin_x, y, title)
    y -= 22

    # Timestamp
    c.setFont("Helvetica", 9)
    c.drawString(margin_x, y, f"Сформировано: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    y -= 20

    # Separator
    c.setStrokeColor(colors.grey)
    c.line(margin_x, y, width - margin_x, y)
    y -= 15

    c.setFont("Helvetica", 11)

    for key, value in data.items():
        _check_space(40)
        # Section heading
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin_x, y, str(key))
        y -= 18
        c.setFont("Helvetica", 11)

        # Render value
        if isinstance(value, dict):
            for sub_k, sub_v in value.items():
                _check_space(16)
                c.drawString(margin_x + 10, y, f"{sub_k}: {sub_v}")
                y -= 16
        elif pd is not None and isinstance(value, pd.DataFrame):
            # Simple table rendering
            cols = list(value.columns)
            col_width = min((width - 2 * margin_x) / max(len(cols), 1), 120)
            for row_idx, row in value.head(50).iterrows():
                _check_space(14)
                line = " | ".join(str(row[c_])[:30] for c_ in cols)
                c.drawString(margin_x + 10, y, line)
                y -= 14
            if len(value) > 50:
                _check_space(14)
                c.drawString(margin_x + 10, y, f"... ({len(value)} строк)")
                y -= 14
        elif isinstance(value, list) and value and isinstance(value[0], dict):
            # List of dicts → table
            cols = list(value[0].keys())
            for row in value[:50]:
                _check_space(14)
                line = " | ".join(str(row.get(c_, ""))[:30] for c_ in cols)
                c.drawString(margin_x + 10, y, line)
                y -= 14
            if len(value) > 50:
                _check_space(14)
                c.drawString(margin_x + 10, y, f"... ({len(value)} строк)")
                y -= 14
        else:
            _check_space(16)
            c.drawString(margin_x + 10, y, str(value)[:200])
            y -= 16

        y -= 8  # gap between sections

    c.save()
    return output_path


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
    from .db import get_conn

    with get_conn() as conn:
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
    from .db import get_conn

    with get_conn() as conn:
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
