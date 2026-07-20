"""
Генерация расширенных sample данных для Generative BI MVP.
Запуск: python generate_data.py
"""
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).parent / "data" / "sample"

# Конфигурация
SUPPLIERS = [
    ("SUP-001", "РусКокс", "Россия", "Новосибирск", 120000, 87.5, 30, 4.2),
    ("SUP-002", "КузбассКокс", "Россия", "Прокопьевск", 80000, 82.0, 30, 3.9),
    ("SUP-003", "Himadri Speciality", "Индия", "Калькутта", 200000, 90.0, 45, 4.5),
    ("SUP-004", "Deza", "Чехия", "Одоловице", 60000, 85.0, 60, 4.1),
    ("SUP-005", "Rain Carbon", "США", "Хьюстон", 150000, 88.0, 45, 4.3),
    ("SUP-006", "ЕВРАЗ-ЗапСибКокс", "Россия", "Нижний Тагил", 95000, 83.5, 30, 4.0),
    ("SUP-007", "JFE Chemical", "Япония", "Кавасаки", 180000, 91.0, 60, 4.6),
]

PLANTS = ["БААЗ", "СААЗ", "БрАЗ"]

random.seed(42)


def generate_purchases(n=60) -> list[dict]:
    """Генерация истории закупок за 18 месяцев."""
    records = []
    start_date = datetime(2024, 7, 1)

    for i in range(n):
        supplier = random.choice(SUPPLIERS)
        days_offset = random.randint(0, 900)  # ponytail: расширен диапазон для будущих поставок
        date = start_date + timedelta(days=days_offset)

        # Сезонность: Q1 и Q4 дороже
        month = date.month
        season_mult = 1.0
        if month in [1, 2, 3, 10, 11, 12]:
            season_mult = 1.05
        elif month in [7, 8, 9]:
            season_mult = 0.95

        # Тренд: slight increase over time
        trend_mult = 1.0 + (days_offset / 540) * 0.08

        base_price = {
            "SUP-001": 44000, "SUP-002": 43500, "SUP-003": 34000,
            "SUP-004": 37000, "SUP-005": 35500, "SUP-006": 43000,
            "SUP-007": 36000,
        }[supplier[0]]

        price = round(base_price * season_mult * trend_mult * random.uniform(0.97, 1.03), -2)
        volume = round(random.uniform(300, 900), 0)
        currency = "USD" if supplier[2] not in ["Россия"] else "RUB"

        if currency == "USD":
            price = round(price / 3000 * random.uniform(0.95, 1.05), 2)  # ~90 RUB/USD

        plant = random.choice(PLANTS)
        transport = random.choice(["ж/д", "авто", "море"])
        incoterm = random.choice(["CIP", "CIF", "FOB", "EXW"])

        planned_date = date + timedelta(days=random.randint(14, 45))
        delay = random.choices([0, random.randint(1, 15)], weights=[0.85, 0.15])[0]
        delivery_date = planned_date + timedelta(days=delay)

        records.append({
            "purchase_id": f"PUR-2024-{i+1:03d}",
            "date": date.strftime("%Y-%m-%d"),
            "supplier_id": supplier[0],
            "supplier_name": supplier[1],
            "material_grade": random.choice(["ПЕК-А", "ПЕК-Б", "Aluminum Grade"]),
            "volume_tons": volume,
            "price_per_ton": price,
            "currency": currency,
            "total_cost": round(volume * price, 2),
            "delivery_date": delivery_date.strftime("%Y-%m-%d"),
            "planned_delivery_date": planned_date.strftime("%Y-%m-%d"),
            "contract_id": f"KC-2024-{random.randint(1, 8):03d}",
            "transport_type": transport,
            "incoterm": incoterm,
            "warehouse": f"{plant}-Склад-{random.randint(1, 3)}",
            "status": "delivered" if delivery_date < datetime.now() else "pending",
            "notes": "",
        })
    return records


def generate_quality(purchases: list[dict]) -> list[dict]:
    """Генерация данных качества для каждой закупки."""
    records = []
    for p in purchases:
        if p["status"] != "delivered":
            continue

        supplier_id = p["supplier_id"]
        # Базовые параметры зависят от поставщика
        base_params = {
            "SUP-001": {"ash": 0.20, "temp": 84, "carbon": 27.8, "density": 1.27},
            "SUP-002": {"ash": 0.22, "temp": 95, "carbon": 29.2, "density": 1.29},
            "SUP-003": {"ash": 0.15, "temp": 88, "carbon": 28.0, "density": 1.28},
            "SUP-004": {"ash": 0.16, "temp": 86, "carbon": 28.3, "density": 1.28},
            "SUP-005": {"ash": 0.14, "temp": 87, "carbon": 28.1, "density": 1.28},
            "SUP-006": {"ash": 0.21, "temp": 96, "carbon": 29.3, "density": 1.30},
            "SUP-007": {"ash": 0.13, "temp": 89, "carbon": 28.5, "density": 1.29},
        }.get(supplier_id, {"ash": 0.18, "temp": 85, "carbon": 28.0, "density": 1.28})

        # Добавляем шум
        ash = round(base_params["ash"] + random.uniform(-0.05, 0.08), 2)
        temp = round(base_params["temp"] + random.uniform(-5, 8), 1)
        carbon = round(base_params["carbon"] + random.uniform(-2, 2), 1)
        density = round(base_params["density"] + random.uniform(-0.03, 0.03), 2)

        # Проверка ТУ
        ash_ok = ash <= 0.30
        temp_ok = 80 <= temp <= 120
        carbon_ok = 25 <= carbon <= 30
        pass_tu = ash_ok and temp_ok and carbon_ok

        records.append({
            "purchase_id": p["purchase_id"],
            "analysis_date": (datetime.strptime(p["delivery_date"], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d"),
            "softening_temp_c": temp,
            "ash_content_pct": ash,
            "carbon_content_pct": carbon,
            "toluene_insolubles_pct": round(random.uniform(10, 15), 1),
            "quinoline_insolubles_pct": round(random.uniform(2.5, 4.5), 1),
            "density_g_cm3": density,
            "moisture_pct": round(random.uniform(0.1, 0.4), 2),
            "sulfur_pct": round(random.uniform(0.4, 0.7), 2),
            "metanthracene_pct": round(random.uniform(7, 10), 1),
            "pass_tu": 1 if pass_tu else 0,
            "tu_number": "ТУ 14-1-53-95",
            "lab_name": random.choice(["ЦЛКП-1", "ЦЛКП-2", "Лаборатория порта"]),
            "non_conformance_note": "" if pass_tu else f"{'Зольность>' if not ash_ok else ''}{'Темп.>' if not temp_ok else ''}{'%C>' if not carbon_ok else ''}".strip(" >"),
        })
    return records


def generate_market_prices() -> list[dict]:
    """Генерация рыночных котировок за 18 месяцев."""
    records = []
    start = datetime(2024, 7, 1)

    for i in range(18):
        date = start + timedelta(days=i * 30)
        month_str = date.strftime("%Y-%m-01")

        # Базовые цены с трендом
        base_rub = 43000 + i * 200  # Рост ~200₽/мес
        base_usd_russia = 420 + i * 5  # Рост

        for region, price_rub, price_usd, source in [
            ("Россия", base_rub + random.randint(-500, 500), None, "Intratec-локальный"),
            ("Китай", None, base_usd_russia - 60 + random.randint(-10, 10), "Intratec"),
            ("США", None, 1000 + random.randint(-20, 20), "Intratec"),
            ("Европа", None, 710 + random.randint(-15, 15), "Intratec"),
        ]:
            records.append({
                "date": month_str,
                "region": region,
                "grade": "алюминиевый" if region == "Россия" else "Aluminum Grade",
                "price_usd_per_mt": price_usd,
                "price_rub_per_ton": price_rub,
                "source": source,
                "basis": "CIP" if region == "Россия" else "FOB",
                "notes": "",
            })
    return records


def generate_production_plan() -> list[dict]:
    """Генерация плана производства за 18 месяцев."""
    records = []
    start = datetime(2024, 7, 1)

    for i in range(18):
        date = start + timedelta(days=i * 30)
        month_str = date.strftime("%Y-%m-01")

        for plant, base_output in [("БААЗ", 42000), ("СААЗ", 36000), ("БрАЗ", 28000)]:
            # Сезонность
            month = date.month
            seasonal = 1.0
            if month in [7, 8]:
                seasonal = 0.90  # Простои
            elif month in [12, 1]:
                seasonal = 1.05

            output = round(base_output * seasonal * random.uniform(0.97, 1.03), 0)
            anode_factor = 0.55
            pitch_pct = 0.28
            pitch_demand = round(output * anode_factor * pitch_pct, 0)

            # Фактический расход (с потерями)
            efficiency = round(random.uniform(94, 98), 1)
            actual_consumed = round(pitch_demand * efficiency / 100, 0)

            records.append({
                "month": month_str,
                "plant": plant,
                "aluminum_output_tons": output,
                "anode_consumption_factor": anode_factor,
                "pitch_content_in_anode_pct": 28,
                "pitch_demand_tons": pitch_demand,
                "actual_pitch_consumed_tons": actual_consumed if i < 12 else 0,
                "efficiency_pct": efficiency if i < 12 else 0,
                "notes": "Простой" if month == 8 and plant == "БААЗ" else "",
            })
    return records


def generate_petroleum_coke(n=40) -> list[dict]:
    """Генерация истории закупок нефтяного кокса за 18 месяцев."""
    COKE_SUPPLIERS = [
        ("SUP-008", "ExxonMobil", "США", "Хьюстон"),
        ("SUP-009", "Saudi Aramco", "Саудовская Аравия", "Рас-Танура"),
        ("SUP-010", "Reliance Industries", "Индия", "Джамнагар"),
        ("SUP-011", "Rosneft", "Россия", "Омск"),
        ("SUP-012", "Лукойл", "Россия", "Пермь"),
    ]
    records = []
    start_date = datetime(2024, 7, 1)

    for i in range(n):
        supplier = random.choice(COKE_SUPPLIERS)
        days_offset = random.randint(0, 540)
        date = start_date + timedelta(days=days_offset)

        month = date.month
        season_mult = 1.0
        if month in [1, 2, 3, 10, 11, 12]:
            season_mult = 1.05
        elif month in [7, 8, 9]:
            season_mult = 0.95

        trend_mult = 1.0 + (days_offset / 540) * 0.06

        coke_type = random.choice(["sponge", "sponge", "sponge", "needle", "fuel"])
        base_price = {
            "sponge": 220, "needle": 400, "fuel": 110,
        }[coke_type]

        price_usd = round(base_price * season_mult * trend_mult * random.uniform(0.95, 1.05), 2)
        volume = round(random.uniform(500, 2000), 0)
        plant = random.choice(PLANTS)

        planned_date = date + timedelta(days=random.randint(20, 50))
        delay = random.choices([0, random.randint(1, 10)], weights=[0.88, 0.12])[0]
        delivery_date = planned_date + timedelta(days=delay)

        ash = round(random.uniform(0.15, 0.35), 2) if coke_type != "fuel" else round(random.uniform(0.5, 1.5), 2)
        sulfur = round(random.uniform(0.2, 0.6), 2) if coke_type == "sponge" else round(random.uniform(1.5, 4.0), 2)

        records.append({
            "coke_id": f"CKE-2024-{i+1:03d}",
            "date": date.strftime("%Y-%m-%d"),
            "supplier_id": supplier[0],
            "supplier_name": supplier[1],
            "coke_type": coke_type,
            "volume_tons": volume,
            "price_per_ton": price_usd,
            "currency": "USD",
            "sulfur_pct": sulfur,
            "ash_content_pct": ash,
            "volatile_matter_pct": round(random.uniform(8, 14), 1),
            "real_density": round(random.uniform(1.95, 2.15), 2),
            "cte_coefficient": round(random.uniform(1.8, 2.8), 2),
            "status": "delivered" if delivery_date < datetime.now() else "pending",
        })
    return records


def generate_inventory(purchases: list[dict], coke_purchases: list[dict]) -> list[dict]:
    """Генерация остатков на складах (snapshots раз в неделю за последние 3 месяца)."""
    records = []
    end_date = datetime(2026, 7, 14)
    start_date = end_date - timedelta(days=90)

    for plant in PLANTS:
        pitch_stock = random.uniform(2000, 5000)
        coke_stock = random.uniform(5000, 12000)

        current = start_date
        while current <= end_date:
            day_of_week = current.weekday()
            if day_of_week == 0:
                for wh_num in range(1, 4):
                    pitch_delta = random.uniform(-200, 250)
                    coke_delta = random.uniform(-500, 600)
                    pitch_stock = max(500, pitch_stock + pitch_delta)
                    coke_stock = max(1000, coke_stock + coke_delta)

                    pitch_safety = 1500
                    coke_safety = 3000
                    pitch_capacity = 8000
                    coke_capacity = 20000

                    records.append({
                        "date": current.strftime("%Y-%m-%d"),
                        "plant": plant,
                        "warehouse": f"{plant}-Склад-{wh_num}",
                        "material_type": "pitch",
                        "material_grade": "ПЕК-А",
                        "volume_tons": round(pitch_stock / 3, 0),
                        "min_safety_stock_tons": round(pitch_safety / 3, 0),
                        "max_capacity_tons": round(pitch_capacity / 3, 0),
                        "days_of_stock": round(pitch_stock / 3 / 200, 1),
                        "notes": "",
                    })
                    records.append({
                        "date": current.strftime("%Y-%m-%d"),
                        "plant": plant,
                        "warehouse": f"{plant}-Склад-{wh_num}",
                        "material_type": "coke",
                        "material_grade": "Sponge",
                        "volume_tons": round(coke_stock / 3, 0),
                        "min_safety_stock_tons": round(coke_safety / 3, 0),
                        "max_capacity_tons": round(coke_capacity / 3, 0),
                        "days_of_stock": round(coke_stock / 3 / 500, 1),
                        "notes": "",
                    })
            current += timedelta(days=1)
    return records


def generate_logistics(purchases: list[dict]) -> list[dict]:
    """Генерация трекинга поставок."""
    records = []
    for p in purchases:
        statuses = ["pending", "shipped", "in_transit", "arrived", "delayed"]
        if p["status"] == "delivered":
            status = random.choice(["arrived", "arrived", "arrived", "delayed"])
        else:
            status = random.choice(["pending", "shipped", "in_transit"])

        deviation = 0
        reason = ""
        if status == "delayed":
            deviation = random.randint(1, 12)
            reason = random.choice([
                "Погодные условия", "Задержка на таможне", "Проблемы с ж/д",
                "Неисправность транспорта", "Очередь на порту",
            ])

        transporters = ["РЖД Логистика", "ПГК", "СДА-Экспресс", "Деловые линии", "FESCO"]
        records.append({
            "purchase_id": p["purchase_id"],
            "ship_date": p.get("planned_delivery_date", ""),
            "current_status": status,
            "eta_date": p.get("delivery_date", ""),
            "actual_arrival_date": p.get("delivery_date", "") if status == "arrived" else "",
            "transporter": random.choice(transporters),
            "transport_number": f"{random.randint(10000000, 99999999)}",
            "deviation_days": deviation,
            "deviation_reason": reason,
            "notes": "",
        })
    return records


def generate_global_trade_flows() -> list[dict]:
    """Генерация данных о мировых потоках пека и кокса."""
    # ponytail: данные на основе SUPPLIERS.md и рыночной статистики
    flows = [
        # Пек: Россия →
        {"source_country": "Россия", "dest_country": "Китай", "material": "pitch", "volume_tons": 180000, "year": 2025},
        {"source_country": "Россия", "dest_country": "Индия", "material": "pitch", "volume_tons": 95000, "year": 2025},
        {"source_country": "Россия", "dest_country": "Европа", "material": "pitch", "volume_tons": 60000, "year": 2025},
        # Пек: Индия →
        {"source_country": "Индия", "dest_country": "Китай", "material": "pitch", "volume_tons": 220000, "year": 2025},
        {"source_country": "Индия", "dest_country": "Ближний Восток", "material": "pitch", "volume_tons": 80000, "year": 2025},
        # Пек: Европа →
        {"source_country": "Европа", "dest_country": "Европа", "material": "pitch", "volume_tons": 150000, "year": 2025},
        {"source_country": "Европа", "dest_country": "Северная Америка", "material": "pitch", "volume_tons": 45000, "year": 2025},
        # Пек: Северная Америка →
        {"source_country": "Северная Америка", "dest_country": "Европа", "material": "pitch", "volume_tons": 35000, "year": 2025},
        {"source_country": "Северная Америка", "dest_country": "Южная Америка", "material": "pitch", "volume_tons": 25000, "year": 2025},
        # Кокс: США →
        {"source_country": "США", "dest_country": "Китай", "material": "petcoke", "volume_tons": 450000, "year": 2025},
        {"source_country": "США", "dest_country": "Индия", "material": "petcoke", "volume_tons": 380000, "year": 2025},
        {"source_country": "США", "dest_country": "Европа", "material": "petcoke", "volume_tons": 220000, "year": 2025},
        # Кокс: Саудовская Аравия →
        {"source_country": "Саудовская Аравия", "dest_country": "Китай", "material": "petcoke", "volume_tons": 350000, "year": 2025},
        {"source_country": "Саудовская Аравия", "dest_country": "Индия", "material": "petcoke", "volume_tons": 280000, "year": 2025},
        # Кокс: Россия →
        {"source_country": "Россия", "dest_country": "Китай", "material": "petcoke", "volume_tons": 200000, "year": 2025},
        {"source_country": "Россия", "dest_country": "Европа", "material": "petcoke", "volume_tons": 120000, "year": 2025},
        # Кокс: Китай (внутренний + импорт)
        {"source_country": "Китай", "dest_country": "Китай", "material": "petcoke", "volume_tons": 800000, "year": 2025},
    ]
    return flows


def save_datasets():
    """Сохранить все датасеты в CSV."""
    purchases = generate_purchases(60)
    quality = generate_quality(purchases)
    market_prices = generate_market_prices()
    production_plan = generate_production_plan()
    coke_purchases = generate_petroleum_coke(40)
    inventory = generate_inventory(purchases, coke_purchases)
    logistics = generate_logistics(purchases)
    global_flows = generate_global_trade_flows()

    pd.DataFrame(purchases).to_csv(DATA_DIR / "purchases.csv", sep=";", index=False, encoding="utf-8")
    pd.DataFrame(quality).to_csv(DATA_DIR / "quality.csv", sep=";", index=False, encoding="utf-8")
    pd.DataFrame(market_prices).to_csv(DATA_DIR / "market_prices.csv", sep=";", index=False, encoding="utf-8")
    pd.DataFrame(production_plan).to_csv(DATA_DIR / "production_plan.csv", sep=";", index=False, encoding="utf-8")
    pd.DataFrame(coke_purchases).to_csv(DATA_DIR / "petroleum_coke.csv", sep=";", index=False, encoding="utf-8")
    pd.DataFrame(inventory).to_csv(DATA_DIR / "inventory.csv", sep=";", index=False, encoding="utf-8")
    pd.DataFrame(logistics).to_csv(DATA_DIR / "logistics.csv", sep=";", index=False, encoding="utf-8")
    pd.DataFrame(global_flows).to_csv(DATA_DIR / "global_trade_flows.csv", sep=";", index=False, encoding="utf-8")

    print(f"Сохранено:")
    print(f"  purchases: {len(purchases)} записей")
    print(f"  quality: {len(quality)} записей")
    print(f"  market_prices: {len(market_prices)} записей")
    print(f"  production_plan: {len(production_plan)} записей")
    print(f"  petroleum_coke: {len(coke_purchases)} записей")
    print(f"  inventory: {len(inventory)} записей")
    print(f"  logistics: {len(logistics)} записей")
    print(f"  global_trade_flows: {len(global_flows)} записей")


if __name__ == "__main__":
    save_datasets()
