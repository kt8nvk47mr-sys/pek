"""Budget vs Fact service: сравнение плановых и фактических затрат.

Сопоставляет данные из budget_plan с фактическими закупками из purchases и petroleum_coke.
"""
from datetime import datetime

import pandas as pd

from .data_service import _clean
from .db import get_connection


def get_budget_vs_fact(year: int | None = None) -> dict:
    """Сравнение бюджета и факта по кварталам и категориям."""
    if year is None:
        year = datetime.now().year
    conn = get_connection()
    try:
        # Бюджет
        budget_df = pd.read_sql(
            "SELECT * FROM budget_plan WHERE year = ?", conn, params=[year],
        )

        # Факт: закупки КУП
        pitch_fact = pd.read_sql(
            """SELECT
                    plant,
                    CASE
                        WHEN CAST(strftime('%m', date) AS INTEGER) <= 3 THEN 'Q1'
                        WHEN CAST(strftime('%m', date) AS INTEGER) <= 6 THEN 'Q2'
                        WHEN CAST(strftime('%m', date) AS INTEGER) <= 9 THEN 'Q3'
                        ELSE 'Q4'
                    END AS quarter,
                    'КУП-закупка' AS category,
                    SUM(volume_tons) AS fact_volume,
                    SUM(total_cost) AS fact_amount
                FROM purchases
                WHERE strftime('%Y', date) = ?
                  AND status = 'delivered' AND currency = 'RUB'
                GROUP BY plant, quarter""",
            conn, params=[str(year)],
        )

        # Факт: закупки кокса (per-plant)
        coke_fact = pd.read_sql(
            """SELECT
                    'ALL' AS plant,
                    CASE
                        WHEN CAST(strftime('%m', date) AS INTEGER) <= 3 THEN 'Q1'
                        WHEN CAST(strftime('%m', date) AS INTEGER) <= 6 THEN 'Q2'
                        WHEN CAST(strftime('%m', date) AS INTEGER) <= 9 THEN 'Q3'
                        ELSE 'Q4'
                    END AS quarter,
                    'кокс-закупка' AS category,
                    SUM(volume_tons) AS fact_volume,
                    SUM(price_per_ton * volume_tons) AS fact_amount
                FROM petroleum_coke
                WHERE strftime('%Y', date) = ? AND status = 'delivered'
                GROUP BY quarter""",
            conn, params=[str(year)],
        )
    finally:
        conn.close()

    # Собираем результат
    results = []

    for _, row in budget_df.iterrows():
        quarter = row["quarter"]
        category = row["category"]
        plant = row["plant"]
        planned_volume = row["planned_volume_tons"]
        planned_amount = row["planned_amount_rub"]

        # Ищем факт
        if "КУП" in category:
            if plant == "ALL":
                mask = pitch_fact["quarter"] == quarter
            else:
                mask = (pitch_fact["quarter"] == quarter) & (pitch_fact["plant"] == plant)
            fact_row = pitch_fact[mask]
        else:
            mask = coke_fact["quarter"] == quarter
            fact_row = coke_fact[mask]

        fact_volume = fact_row["fact_volume"].sum() if not fact_row.empty else 0
        fact_amount = fact_row["fact_amount"].sum() if not fact_row.empty else 0

        volume_deviation = fact_volume - (_clean(planned_volume) or 0)
        amount_deviation = fact_amount - (_clean(planned_amount) or 0)
        safe_planned = _clean(planned_amount) or 0
        amount_deviation_pct = (amount_deviation / safe_planned * 100) if safe_planned else 0

        results.append({
            "year": year,
            "quarter": quarter,
            "category": category,
            "plant": plant,
            "planned_volume": _clean(planned_volume),
            "planned_amount": _clean(planned_amount),
            "fact_volume": _clean(round(fact_volume, 1)),
            "fact_amount": _clean(round(fact_amount, 0)),
            "volume_deviation": _clean(round(volume_deviation, 1)),
            "amount_deviation": _clean(round(amount_deviation, 0)),
            "amount_deviation_pct": _clean(round(amount_deviation_pct, 1)),
            "notes": row["notes"] if pd.notna(row.get("notes")) else "",
        })

    # Агрегация по кварталам
    quarterly_summary = {}
    for r in results:
        q = r["quarter"]
        if q not in quarterly_summary:
            quarterly_summary[q] = {"planned": 0, "fact": 0, "count": 0}
        quarterly_summary[q]["planned"] += r["planned_amount"] or 0
        quarterly_summary[q]["fact"] += r["fact_amount"] or 0
        quarterly_summary[q]["count"] += 1

    summary = []
    for q in ["Q1", "Q2", "Q3", "Q4", "ALL"]:
        if q in quarterly_summary:
            s = quarterly_summary[q]
            deviation = s["fact"] - s["planned"]
            summary.append({
                "quarter": q,
                "planned": _clean(s["planned"]),
                "fact": _clean(round(s["fact"], 0)),
                "deviation": _clean(round(deviation, 0)),
                "deviation_pct": _clean(round(deviation / s["planned"] * 100, 1) if s["planned"] else 0),
            })

    # Общий итог
    total_planned = sum(r["planned_amount"] or 0 for r in results)
    total_fact = sum(r["fact_amount"] or 0 for r in results)

    return {
        "year": year,
        "total_planned": _clean(total_planned),
        "total_fact": _clean(round(total_fact, 0)),
        "total_deviation": _clean(round(total_fact - total_planned, 0)),
        "total_deviation_pct": _clean(round((total_fact - total_planned) / total_planned * 100, 1) if total_planned else 0),
        "quarterly_summary": summary,
        "details": results,
    }


def get_budget_treemap(year: int | None = None) -> list[dict]:
    """Агрегация бюджета по категориям и площадкам для treemap."""
    if year is None:
        year = datetime.now().year
    data = get_budget_vs_fact(year)
    agg: dict[tuple[str, str], dict] = {}
    for d in data["details"]:
        key = (d["category"], d["plant"])
        if key not in agg:
            agg[key] = {"category": d["category"], "plant": d["plant"], "planned": 0, "fact": 0}
        agg[key]["planned"] += d["planned_amount"] or 0
        agg[key]["fact"] += d["fact_amount"] or 0
    result = []
    for (cat, plant), v in agg.items():
        result.append({
            "name": f"{cat} / {plant}",
            "category": cat,
            "plant": plant,
            "size": _clean(v["planned"]),
            "fact": _clean(v["fact"]),
        })
    return sorted(result, key=lambda x: x["size"] or 0, reverse=True)
