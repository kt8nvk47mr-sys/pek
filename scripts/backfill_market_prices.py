"""Backfill market_prices with 2+ years of synthetic data for seasonality analysis."""
import sqlite3
import random
from datetime import datetime, timedelta


# Existing regions/grades and their price ranges (from actual data)
MATERIALS = [
    # (region, grade, price_rub_range, price_usd_range, source, basis)
    ("Россия", "алюминиевый",       (41000, 47000), None,           "Intratec-локальный", "CIP"),
    ("Китай",  "Aluminum Grade",    None,          (340, 460),      "Intratec",           "FOB"),
    ("США",    "Aluminum Grade",    None,          (960, 1050),     "Intratec",           "FOB"),
    ("Европа", "Aluminum Grade",    None,          (680, 740),      "Intratec",           "FOB"),
]

# Seasonal factors: higher in winter (demand spike), lower in summer
SEASONAL_FACTOR = {
    1: 1.08, 2: 1.06, 3: 1.02,
    4: 1.00, 5: 0.98, 6: 0.95,
    7: 0.94, 8: 0.95, 9: 0.98,
    10: 1.02, 11: 1.05, 12: 1.07,
}

# Slight upward trend over years to mimic real market
YEAR_TREND = {2023: 0.95, 2024: 1.00, 2025: 1.05}


def backfill(db_path: str = "pitch_bi.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    start = datetime(2023, 1, 1)
    end = datetime(2025, 12, 31)

    inserted = 0
    current = start
    while current <= end:
        month = current.month
        year = current.year
        season = SEASONAL_FACTOR.get(month, 1.0)
        trend = YEAR_TREND.get(year, 1.0)
        factor = season * trend

        for region, grade, rub_range, usd_range, source, basis in MATERIALS:
            price_rub = None
            price_usd = None

            if rub_range:
                price_rub = round(random.uniform(*rub_range) * factor, 2)
            if usd_range:
                price_usd = round(random.uniform(*usd_range) * factor, 2)

            cursor.execute(
                """INSERT OR IGNORE INTO market_prices
                   (date, region, grade, price_usd_per_mt, price_rub_per_ton, source, basis)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (current.strftime("%Y-%m-%d"), region, grade, price_usd, price_rub, source, basis),
            )
            if cursor.rowcount > 0:
                inserted += 1

        # advance to next month
        current = (current.replace(day=28) + timedelta(days=4)).replace(day=1)

    conn.commit()
    conn.close()
    print(f"Backfilled {inserted} rows into market_prices from {start.date()} to {end.date()}")


if __name__ == "__main__":
    backfill()
