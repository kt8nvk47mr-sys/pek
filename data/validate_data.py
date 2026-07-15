"""
Валидация и загрузка данных для Generative BI MVP — Закупки КУП
Запуск: python validate_data.py
"""
import os
import sys
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).parent

# MVP datasets (required) and Post-MVP datasets (optional)
MVP_DATASETS = ["purchases", "quality", "suppliers", "market_prices",
                "production_plan", "contracts"]
POST_MVP_DATASETS = ["inventory", "logistics", "budget_plan"]

SCHEMAS = {
    "purchases": {
        "required": ["purchase_id", "date", "supplier_id", "supplier_name",
                      "material_grade", "volume_tons", "price_per_ton",
                      "currency", "status"],
        "date_cols": ["date", "delivery_date", "planned_delivery_date"],
        "numeric_cols": ["volume_tons", "price_per_ton", "total_cost"],
    },
    "quality": {
        "required": ["purchase_id", "analysis_date", "softening_temp_c",
                      "ash_content_pct", "carbon_content_pct", "pass_tu"],
        "date_cols": ["analysis_date"],
        "numeric_cols": ["softening_temp_c", "ash_content_pct", "carbon_content_pct",
                         "toluene_insolubles_pct", "quinoline_insolubles_pct",
                         "density_g_cm3", "moisture_pct", "sulfur_pct",
                         "metanthracene_pct"],
    },
    "suppliers": {
        "required": ["supplier_id", "name", "country", "is_active"],
        "date_cols": [],
        "numeric_cols": ["production_capacity_tons_year", "reliability_score",
                         "payment_terms_days", "quality_rating"],
    },
    "market_prices": {
        "required": ["date", "region", "price_usd_per_mt", "source"],
        "date_cols": ["date"],
        "numeric_cols": ["price_usd_per_mt", "price_rub_per_ton"],
    },
    "production_plan": {
        "required": ["month", "plant", "aluminum_output_tons"],
        "date_cols": ["month"],
        "numeric_cols": ["aluminum_output_tons", "anode_consumption_factor",
                         "pitch_content_in_anode_pct", "pitch_demand_tons",
                         "actual_pitch_consumed_tons", "efficiency_pct"],
    },
    "contracts": {
        "required": ["contract_id", "supplier_id", "date_signed",
                      "date_start", "date_end", "status"],
        "date_cols": ["date_signed", "date_start", "date_end"],
        "numeric_cols": ["volume_tons", "price_per_ton", "payment_terms_days"],
    },
    # Post-MVP datasets (optional but validated if present)
    "inventory": {
        "required": ["date", "plant", "pitch_grade", "volume_tons"],
        "date_cols": ["date"],
        "numeric_cols": ["volume_tons", "min_safety_stock_tons",
                         "max_capacity_tons", "days_of_stock"],
    },
    "logistics": {
        "required": ["purchase_id", "current_status"],
        "date_cols": ["ship_date", "eta_date", "actual_arrival_date"],
        "numeric_cols": ["deviation_days"],
    },
    "budget_plan": {
        "required": ["year", "category", "planned_amount_rub"],
        "date_cols": [],
        "numeric_cols": ["planned_volume_tons", "planned_amount_rub"],
    },
}


def find_file(dataset_name: str) -> Path | None:
    """Найти файл датасета (CSV, XLSX, JSON) в data/ или data/sample/."""
    for subdir in [DATA_DIR, DATA_DIR / "sample"]:
        for ext in ["csv", "xlsx", "json"]:
            path = subdir / f"{dataset_name}.{ext}"
            if path.exists():
                return path
    return None


def load_dataset(name: str) -> pd.DataFrame | None:
    path = find_file(name)
    if path is None:
        return None
    if path.suffix == ".csv":
        return pd.read_csv(path, sep=";", encoding="utf-8")
    elif path.suffix == ".xlsx":
        return pd.read_excel(path)
    elif path.suffix == ".json":
        import json
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return pd.DataFrame(data.get("records", data))
    return None


def validate(name: str, df: pd.DataFrame, schema: dict) -> list[str]:
    errors = []
    # Проверка обязательных полей
    missing = [c for c in schema["required"] if c not in df.columns]
    if missing:
        errors.append(f"Отсутствуют обязательные колонки: {missing}")

    # Проверка типов дат
    for col in schema["date_cols"]:
        if col in df.columns:
            try:
                pd.to_datetime(df[col].dropna())
            except Exception:
                errors.append(f"Колонка '{col}' не конвертируется в дату")

    # Проверка числовых
    for col in schema["numeric_cols"]:
        if col in df.columns:
            numeric = pd.to_numeric(df[col], errors="coerce")
            bad = numeric.isna() & df[col].notna()
            if bad.any():
                errors.append(f"Колонка '{col}' содержит нечисловые значения "
                              f"(строки: {df[bad].index.tolist()[:5]})")

    # Проверка на пустой датасет
    if len(df) == 0:
        errors.append("Датасет пуст (0 записей)")

    return errors


def check_referential_integrity(datasets: dict[str, pd.DataFrame]) -> list[str]:
    warnings = []

    # purchases.supplier_id → suppliers.supplier_id
    if "purchases" in datasets and "suppliers" in datasets:
        pur_sup = set(datasets["purchases"]["supplier_id"].dropna())
        sup_ids = set(datasets["suppliers"]["supplier_id"])
        orphans = pur_sup - sup_ids
        if orphans:
            warnings.append(f"purchases: supplier_id не найден в suppliers: {orphans}")

    # quality.purchase_id → purchases.purchase_id
    if "quality" in datasets and "purchases" in datasets:
        q_pur = set(datasets["quality"]["purchase_id"].dropna())
        pur_ids = set(datasets["purchases"]["purchase_id"])
        orphans = q_pur - pur_ids
        if orphans:
            warnings.append(f"quality: purchase_id не найден в purchases: {orphans}")

    # logistics.purchase_id → purchases.purchase_id
    if "logistics" in datasets and "purchases" in datasets:
        log_pur = set(datasets["logistics"]["purchase_id"].dropna())
        pur_ids = set(datasets["purchases"]["purchase_id"])
        orphans = log_pur - pur_ids
        if orphans:
            warnings.append(f"logistics: purchase_id не найден в purchases: {orphans}")

    return warnings


def main():
    print("=" * 60)
    print("  Валидация данных — Generative BI MVP (Закупки КУП)")
    print("=" * 60)

    all_ok = True
    datasets = {}

    # Validate MVP datasets (required)
    for name in MVP_DATASETS:
        schema = SCHEMAS[name]
        print(f"\n[{name.upper()}] (MVP)")
        df = load_dataset(name)
        if df is None:
            print(f"  ✗ Файл не найден — ОШИБКА (обязателен для MVP)")
            all_ok = False
            continue

        print(f"  Загружено: {len(df)} записей, {len(df.columns)} колонок")
        errors = validate(name, df, schema)
        datasets[name] = df

        if errors:
            all_ok = False
            for e in errors:
                print(f"  ✗ {e}")
        else:
            print(f"  ✓ Валидация пройдена")

    # Validate Post-MVP datasets (optional)
    post_mvp_found = []
    for name in POST_MVP_DATASETS:
        schema = SCHEMAS[name]
        print(f"\n[{name.upper()}] (Post-MVP)")
        df = load_dataset(name)
        if df is None:
            print(f"  ⚠ Файл не найден — пропуск (не критично)")
            continue

        print(f"  Загружено: {len(df)} записей, {len(df.columns)} колонок")
        errors = validate(name, df, schema)
        datasets[name] = df
        post_mvp_found.append(name)

        if errors:
            for e in errors:
                print(f"  ⚠ {e}")
        else:
            print(f"  ✓ Валидация пройдена")

    if post_mvp_found:
        print(f"\n  Post-MVP данные найдены: {', '.join(post_mvp_found)}")

    if len(datasets) > 1:
        print(f"\n[СВЯЗИ МЕЖДУ ТАБЛИЦАМИ]")
        warnings = check_referential_integrity(datasets)
        if warnings:
            for w in warnings:
                print(f"  ⚠ {w}")
        else:
            print(f"  ✓ Все ссылки целостны")

    print("\n" + "=" * 60)
    if all_ok:
        print("  РЕЗУЛЬТАТ: Все данные готовы к использованию")
    else:
        print("  РЕЗУЛЬТАТ: Есть ошибки — исправьте перед запуском MVP")
    print("=" * 60)

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
