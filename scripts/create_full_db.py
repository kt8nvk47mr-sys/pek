"""
Создание полной SQLite базы данных со всеми 14 таблицами и заполнение семплами.
Запуск: python scripts/create_full_db.py
"""
import sqlite3
import csv
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "pitch_bi.db"
SAMPLE_DIR = Path(__file__).parent.parent / "data" / "sample"

# Все таблицы и их CSV-файлы
TABLES = {
    "purchases": "purchases.csv",
    "quality": "quality.csv",
    "suppliers": "suppliers.csv",
    "market_prices": "market_prices.csv",
    "production_plan": "production_plan.csv",
    "contracts": "contracts.csv",
    "inventory": "inventory.csv",
    "logistics": "logistics.csv",
    "budget_plan": "budget_plan.csv",
    "contract_pricing_formulas": "contract_pricing_formulas.csv",
    "petroleum_coke": "petroleum_coke.csv",
    "lme_prices": "lme_prices.csv",
    "production_log": "production_log.csv",
    "global_trade_flows": "global_trade_flows.csv",
    "exchange_rates": "exchange_rates.csv",
    "baaninfo_prices": "baaninfo_prices.csv",
    "argus_prices": "argus_prices.csv",
    "bauxite": "bauxite.csv",
    "alumina": "alumina.csv",
    "anodes": "anodes.csv",
    "oil_products": "oil_products.csv",
    "coal": "coal.csv",
    "gas_contracts": "gas_contracts.csv",
    "energy_contracts": "energy_contracts.csv",
    "energy_consumption": "energy_consumption.csv",
    "caustic_soda": "caustic_soda.csv",
    "cryolite_fluorides": "cryolite_fluorides.csv",
    "ligature": "ligature.csv",
    "flux_additives": "flux_additives.csv",
    "refractory": "refractory.csv",
    "opponents": "opponents.csv",
    "negotiations": "negotiations.csv",
    "audio_recordings": "audio_recordings.csv",
    "transcripts": "transcripts.csv",
}

# SQL для создания таблиц
CREATE_TABLES = {
    "purchases": """
        CREATE TABLE IF NOT EXISTS purchases (
            purchase_id TEXT PRIMARY KEY,
            date TEXT,
            supplier_id TEXT,
            supplier_name TEXT,
            material_grade TEXT,
            volume_tons REAL,
            price_per_ton REAL,
            currency TEXT,
            total_cost REAL,
            delivery_date TEXT,
            planned_delivery_date TEXT,
            contract_id TEXT,
            transport_type TEXT,
            incoterm TEXT,
            warehouse TEXT,
            plant TEXT,
            status TEXT,
            notes TEXT
        )
    """,
    "quality": """
        CREATE TABLE IF NOT EXISTS quality (
            purchase_id TEXT PRIMARY KEY,
            analysis_date TEXT,
            softening_temp_c REAL,
            ash_content_pct REAL,
            carbon_content_pct REAL,
            toluene_insolubles_pct REAL,
            quinoline_insolubles_pct REAL,
            density_g_cm3 REAL,
            moisture_pct REAL,
            sulfur_pct REAL,
            metanthracene_pct REAL,
            pass_tu INTEGER,
            tu_number TEXT,
            lab_name TEXT,
            non_conformance_note TEXT
        )
    """,
    "suppliers": """
        CREATE TABLE IF NOT EXISTS suppliers (
            supplier_id TEXT PRIMARY KEY,
            name TEXT,
            country TEXT,
            city TEXT,
            production_capacity_tons_year INTEGER,
            reliability_score REAL,
            payment_terms_days INTEGER,
            quality_rating REAL,
            certifications TEXT,
            contact_person TEXT,
            contact_email TEXT,
            contract_types TEXT,
            material_category TEXT,
            is_active INTEGER,
            notes TEXT
        )
    """,
    "market_prices": """
        CREATE TABLE IF NOT EXISTS market_prices (
            date TEXT,
            region TEXT,
            grade TEXT,
            price_usd_per_mt REAL,
            price_rub_per_ton REAL,
            source TEXT,
            basis TEXT,
            notes TEXT
        )
    """,
    "production_plan": """
        CREATE TABLE IF NOT EXISTS production_plan (
            month TEXT,
            plant TEXT,
            aluminum_output_tons REAL,
            anode_consumption_factor REAL,
            pitch_content_in_anode_pct INTEGER,
            pitch_demand_tons REAL,
            actual_pitch_consumed_tons REAL,
            efficiency_pct REAL,
            notes TEXT
        )
    """,
    "contracts": """
        CREATE TABLE IF NOT EXISTS contracts (
            contract_id TEXT PRIMARY KEY,
            supplier_id TEXT,
            date_signed TEXT,
            date_start TEXT,
            date_end TEXT,
            volume_tons INTEGER,
            price_per_ton INTEGER,
            currency TEXT,
            payment_terms_days INTEGER,
            delivery_schedule TEXT,
            quality_requirements TEXT,
            penalty_clause TEXT,
            status TEXT,
            notes TEXT
        )
    """,
    "inventory": """
        CREATE TABLE IF NOT EXISTS inventory (
            date TEXT,
            plant TEXT,
            warehouse TEXT,
            material_type TEXT,
            material_grade TEXT,
            volume_tons REAL,
            min_safety_stock_tons REAL,
            max_capacity_tons REAL,
            days_of_stock REAL,
            notes TEXT
        )
    """,
    "logistics": """
        CREATE TABLE IF NOT EXISTS logistics (
            purchase_id TEXT PRIMARY KEY,
            ship_date TEXT,
            current_status TEXT,
            eta_date TEXT,
            actual_arrival_date TEXT,
            transporter TEXT,
            transport_number TEXT,
            deviation_days INTEGER,
            deviation_reason TEXT,
            notes TEXT
        )
    """,
    "budget_plan": """
        CREATE TABLE IF NOT EXISTS budget_plan (
            year INTEGER,
            quarter TEXT,
            category TEXT,
            plant TEXT,
            planned_volume_tons REAL,
            planned_amount_rub INTEGER,
            currency TEXT,
            notes TEXT
        )
    """,
    "contract_pricing_formulas": """
        CREATE TABLE IF NOT EXISTS contract_pricing_formulas (
            formula_id TEXT PRIMARY KEY,
            contract_id TEXT,
            supplier_id TEXT,
            formula_type TEXT,
            base_price_component TEXT,
            base_price_value INTEGER,
            currency TEXT,
            indexation_method TEXT,
            indexation_index TEXT,
            indexation_frequency TEXT,
            premium_or_discount REAL,
            premium_pct REAL,
            volume_discount_threshold_tons INTEGER,
            volume_discount_pct REAL,
            penalty_per_day_pct REAL,
            logistics_included TEXT,
            logistics_cost_per_ton INTEGER,
            currency_hedge TEXT,
            valid_from TEXT,
            valid_to TEXT,
            is_active INTEGER,
            notes TEXT
        )
    """,
    "petroleum_coke": """
        CREATE TABLE IF NOT EXISTS petroleum_coke (
            coke_id TEXT PRIMARY KEY,
            date TEXT,
            supplier_id TEXT,
            supplier_name TEXT,
            coke_type TEXT,
            volume_tons REAL,
            price_per_ton REAL,
            currency TEXT,
            sulfur_pct REAL,
            ash_content_pct REAL,
            volatile_matter_pct REAL,
            real_density REAL,
            cte_coefficient REAL,
            status TEXT
        )
    """,
    "lme_prices": """
        CREATE TABLE IF NOT EXISTS lme_prices (
            date TEXT,
            metal TEXT,
            contract_month TEXT,
            price_usd_per_ton REAL,
            currency TEXT,
            exchange TEXT,
            price_type TEXT,
            volume_tons REAL,
            open_interest REAL,
            source TEXT,
            notes TEXT
        )
    """,
    "production_log": """
        CREATE TABLE IF NOT EXISTS production_log (
            incident_id TEXT PRIMARY KEY,
            date TEXT,
            plant TEXT,
            line TEXT,
            shift TEXT,
            incident_type TEXT,
            severity TEXT,
            description TEXT,
            root_cause TEXT,
            ash_content_pct REAL,
            pitch_grade TEXT,
            supplier_name TEXT,
            downtime_hours REAL,
            defect_tons REAL,
            corrective_action TEXT,
            status TEXT,
            resolved_date TEXT,
            notes TEXT
        )
    """,
    "global_trade_flows": """
        CREATE TABLE IF NOT EXISTS global_trade_flows (
            source_country TEXT,
            dest_country TEXT,
            material TEXT,
            volume_tons REAL,
            year INTEGER
        )
    """,
    "exchange_rates": """
        CREATE TABLE IF NOT EXISTS exchange_rates (
            date TEXT,
            currency_pair TEXT,
            rate REAL,
            source TEXT,
            notes TEXT
        )
    """,
    "baaninfo_prices": """
        CREATE TABLE IF NOT EXISTS baaninfo_prices (
            date TEXT,
            product TEXT,
            grade TEXT,
            region TEXT,
            price_usd_per_ton REAL,
            price_rub_per_ton REAL,
            currency TEXT,
            basis TEXT,
            source TEXT,
            notes TEXT
        )
    """,
    "argus_prices": """
        CREATE TABLE IF NOT EXISTS argus_prices (
            date TEXT,
            product TEXT,
            grade TEXT,
            region TEXT,
            price_usd_per_ton REAL,
            price_rub_per_ton REAL,
            currency TEXT,
            basis TEXT,
            assessment TEXT,
            source TEXT,
            notes TEXT
        )
    """,
    "bauxite": """
        CREATE TABLE IF NOT EXISTS bauxite (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER,
            deposit TEXT,
            Al2O3_pct REAL,
            SiO2_pct REAL,
            Fe2O3_pct REAL,
            TiO2_pct REAL,
            price_per_ton REAL,
            moisture_pct REAL,
            delivery_date TEXT,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )
    """,
    "alumina": """
        CREATE TABLE IF NOT EXISTS alumina (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER,
            grade TEXT,
            price_per_ton REAL,
            Al2O3_pct REAL,
            Na2O_pct REAL,
            Fe2O3_pct REAL,
            SiO2_pct REAL,
            LOI_pct REAL,
            delivery_date TEXT,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )
    """,
    "anodes": """
        CREATE TABLE IF NOT EXISTS anodes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            anode_type TEXT,
            recipe_id TEXT,
            coke_consumption_tons REAL,
            pitch_consumption_tons REAL,
            baking_cost REAL,
            quality_grade TEXT,
            production_date TEXT
        )
    """,
    "oil_products": """
        CREATE TABLE IF NOT EXISTS oil_products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_type TEXT,
            supplier_id INTEGER,
            price_per_ton REAL,
            density REAL,
            sulfur_pct REAL,
            flash_point REAL,
            delivery_date TEXT,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )
    """,
    "coal": """
        CREATE TABLE IF NOT EXISTS coal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            coal_type TEXT,
            supplier_id INTEGER,
            price_per_ton REAL,
            calorific_value_kcal REAL,
            ash_pct REAL,
            moisture_pct REAL,
            sulfur_pct REAL,
            delivery_date TEXT,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )
    """,
    "gas_contracts": """
        CREATE TABLE IF NOT EXISTS gas_contracts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER,
            tariff_per_m3 REAL,
            volume_m3 REAL,
            heating_value REAL,
            period TEXT,
            pressure_mpa REAL,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )
    """,
    "energy_contracts": """
        CREATE TABLE IF NOT EXISTS energy_contracts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER,
            tariff_per_mwh REAL,
            peak_offpeak_ratio REAL,
            capacity_mw REAL,
            voltage_class TEXT,
            period TEXT,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )
    """,
    "energy_consumption": """
        CREATE TABLE IF NOT EXISTS energy_consumption (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plant_id INTEGER,
            month TEXT,
            electricity_mwh REAL,
            gas_m3 REAL,
            fuel_tons REAL,
            production_volume REAL,
            intensity_kwh_per_ton REAL
        )
    """,
    "caustic_soda": """
        CREATE TABLE IF NOT EXISTS caustic_soda (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER,
            price_per_ton REAL,
            NaOH_concentration_pct REAL,
            purity_pct REAL,
            delivery_date TEXT,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )
    """,
    "cryolite_fluorides": """
        CREATE TABLE IF NOT EXISTS cryolite_fluorides (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            material_type TEXT,
            supplier_id INTEGER,
            price_per_ton REAL,
            purity_pct REAL,
            moisture_pct REAL,
            delivery_date TEXT,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )
    """,
    "ligature": """
        CREATE TABLE IF NOT EXISTS ligature (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alloy_element TEXT,
            supplier_id INTEGER,
            price_per_ton REAL,
            purity_pct REAL,
            grade TEXT,
            delivery_date TEXT,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )
    """,
    "flux_additives": """
        CREATE TABLE IF NOT EXISTS flux_additives (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            material_type TEXT,
            supplier_id INTEGER,
            price_per_ton REAL,
            purity_pct REAL,
            delivery_date TEXT,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )
    """,
    "refractory": """
        CREATE TABLE IF NOT EXISTS refractory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            material_type TEXT,
            supplier_id INTEGER,
            price_per_ton REAL,
            lifespan_hours REAL,
            temperature_rating REAL,
            delivery_date TEXT,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )
    """,
    "opponents": """
        CREATE TABLE IF NOT EXISTS opponents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER,
            name TEXT,
            role TEXT,
            company TEXT,
            contact_info TEXT,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )
    """,
    "negotiations": """
        CREATE TABLE IF NOT EXISTS negotiations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opponent_id INTEGER,
            date TEXT,
            topic TEXT,
            our_goals TEXT,
            outcome TEXT,
            notes TEXT,
            audio_file_path TEXT,
            FOREIGN KEY (opponent_id) REFERENCES opponents(id)
        )
    """,
    "audio_recordings": """
        CREATE TABLE IF NOT EXISTS audio_recordings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            negotiation_id INTEGER,
            file_path TEXT,
            duration_sec INTEGER,
            format TEXT,
            transcription_status TEXT DEFAULT 'pending',
            FOREIGN KEY (negotiation_id) REFERENCES negotiations(id)
        )
    """,
    "transcripts": """
        CREATE TABLE IF NOT EXISTS transcripts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recording_id INTEGER,
            text TEXT,
            language TEXT DEFAULT 'ru',
            word_count INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (recording_id) REFERENCES audio_recordings(id)
        )
    """,
    "transcript_segments": """
        CREATE TABLE IF NOT EXISTS transcript_segments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transcript_id INTEGER,
            speaker TEXT,
            text TEXT,
            start_time REAL,
            end_time REAL,
            sentiment TEXT,
            FOREIGN KEY (transcript_id) REFERENCES transcripts(id)
        )
    """,
    "opponent_profiles": """
        CREATE TABLE IF NOT EXISTS opponent_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opponent_id INTEGER,
            negotiation_style TEXT,
            pressure_tactics TEXT,
            weaknesses TEXT,
            strengths TEXT,
            communication_patterns TEXT,
            risk_tolerance TEXT,
            trigger_topics TEXT,
            concession_patterns TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (opponent_id) REFERENCES opponents(id)
        )
    """,
    "negotiation_strategies": """
        CREATE TABLE IF NOT EXISTS negotiation_strategies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opponent_id INTEGER,
            scenario TEXT,
            recommended_approach TEXT,
            dos_and_donts TEXT,
            opening_lines TEXT,
            concessions_strategy TEXT,
            key_arguments TEXT,
            topics_to_avoid TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (opponent_id) REFERENCES opponents(id)
        )
    """,
    "users": """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'viewer',
            display_name TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """,
    "simulation_sessions": """
        CREATE TABLE IF NOT EXISTS simulation_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            opponent_id INTEGER,
            scenario TEXT,
            messages TEXT,
            score REAL,
            feedback TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (opponent_id) REFERENCES opponents(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """,
    "achievements": """
        CREATE TABLE IF NOT EXISTS achievements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            achievement_type TEXT NOT NULL,
            achievement_name TEXT NOT NULL,
            description TEXT,
            points INTEGER DEFAULT 0,
            unlocked_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """,
    "user_levels": """
        CREATE TABLE IF NOT EXISTS user_levels (
            user_id INTEGER PRIMARY KEY,
            level INTEGER DEFAULT 1,
            experience INTEGER DEFAULT 0,
            total_sessions INTEGER DEFAULT 0,
            total_score REAL DEFAULT 0,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """,
    "opponent_notes": """
        CREATE TABLE IF NOT EXISTS opponent_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            negotiation_id INTEGER NOT NULL,
            author TEXT NOT NULL,
            text TEXT NOT NULL,
            category TEXT DEFAULT 'insight',
            sentiment REAL,
            importance INTEGER DEFAULT 3,
            linked_segment_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (negotiation_id) REFERENCES negotiations(id),
            FOREIGN KEY (linked_segment_id) REFERENCES transcript_segments(id)
        )
    """,
    "reference_examples": """
        CREATE TABLE IF NOT EXISTS reference_examples (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opponent_id INTEGER,
            transcript_segment_id INTEGER,
            context TEXT,
            action TEXT NOT NULL,
            outcome TEXT,
            tags TEXT,
            confirmed_by TEXT,
            is_confirmed INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (opponent_id) REFERENCES opponents(id),
            FOREIGN KEY (transcript_segment_id) REFERENCES transcript_segments(id)
        )
    """,
}

# Индексы
INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_purchases_date ON purchases(date)",
    "CREATE INDEX IF NOT EXISTS idx_purchases_supplier ON purchases(supplier_id)",
    "CREATE INDEX IF NOT EXISTS idx_purchases_plant ON purchases(plant)",
    "CREATE INDEX IF NOT EXISTS idx_purchases_status ON purchases(status)",
    "CREATE INDEX IF NOT EXISTS idx_quality_purchase ON quality(purchase_id)",
    "CREATE INDEX IF NOT EXISTS idx_market_prices_date ON market_prices(date)",
    "CREATE INDEX IF NOT EXISTS idx_market_prices_region ON market_prices(region)",
    "CREATE INDEX IF NOT EXISTS idx_production_plan_plant ON production_plan(plant)",
    "CREATE INDEX IF NOT EXISTS idx_production_plan_month ON production_plan(month)",
    "CREATE INDEX IF NOT EXISTS idx_contracts_supplier ON contracts(supplier_id)",
    "CREATE INDEX IF NOT EXISTS idx_inventory_date ON inventory(date)",
    "CREATE INDEX IF NOT EXISTS idx_inventory_plant ON inventory(plant)",
    "CREATE INDEX IF NOT EXISTS idx_logistics_status ON logistics(current_status)",
    "CREATE INDEX IF NOT EXISTS idx_budget_plan_year ON budget_plan(year)",
    "CREATE INDEX IF NOT EXISTS idx_contract_pricing_contract ON contract_pricing_formulas(contract_id)",
    "CREATE INDEX IF NOT EXISTS idx_petroleum_coke_date ON petroleum_coke(date)",
    "CREATE INDEX IF NOT EXISTS idx_petroleum_coke_supplier ON petroleum_coke(supplier_id)",
    "CREATE INDEX IF NOT EXISTS idx_lme_prices_date ON lme_prices(date)",
    "CREATE INDEX IF NOT EXISTS idx_lme_prices_metal ON lme_prices(metal)",
    "CREATE INDEX IF NOT EXISTS idx_production_log_date ON production_log(date)",
    "CREATE INDEX IF NOT EXISTS idx_production_log_plant ON production_log(plant)",
    "CREATE INDEX IF NOT EXISTS idx_production_log_type ON production_log(incident_type)",
    "CREATE INDEX IF NOT EXISTS idx_exchange_rates_date ON exchange_rates(date)",
    "CREATE INDEX IF NOT EXISTS idx_exchange_rates_pair ON exchange_rates(currency_pair)",
    "CREATE INDEX IF NOT EXISTS idx_baaninfo_date ON baaninfo_prices(date)",
    "CREATE INDEX IF NOT EXISTS idx_baaninfo_product ON baaninfo_prices(product)",
    "CREATE INDEX IF NOT EXISTS idx_argus_date ON argus_prices(date)",
    "CREATE INDEX IF NOT EXISTS idx_argus_product ON argus_prices(product)",
]


def parse_csv_value(value: str, col_type: str = "TEXT"):
    """Парсинг значения CSV с учётом типов."""
    if value == "" or value is None:
        return None
    if col_type == "INTEGER":
        try:
            return int(float(value))
        except (ValueError, TypeError):
            return None
    if col_type == "REAL":
        try:
            return float(value)
        except (ValueError, TypeError):
            return None
    return value


def detect_type(values: list):
    """Определение типа столбца по значениям."""
    for v in values:
        if v == "" or v is None:
            continue
        try:
            int(v)
            return "INTEGER"
        except (ValueError, TypeError):
            pass
        try:
            float(v)
            return "REAL"
        except (ValueError, TypeError):
            pass
    return "TEXT"


def create_database():
    """Создание БД и импорт данных."""
    # Удаляем старую БД если есть
    if DB_PATH.exists():
        DB_PATH.unlink()
        print(f"Удалена старая БД: {DB_PATH}")

    conn = sqlite3.connect(str(DB_PATH))
    cur = conn.cursor()

    # Включаем WAL mode для производительности
    cur.execute("PRAGMA journal_mode=WAL")
    cur.execute("PRAGMA synchronous=NORMAL")

    # Создаём таблицы
    print("Создание таблиц...")
    for table_name, sql in CREATE_TABLES.items():
        cur.execute(sql)
        print(f"  ✓ {table_name}")

    # Создаём индексы
    print("\nСоздание индексов...")
    for idx_sql in INDEXES:
        cur.execute(idx_sql)
    print(f"  ✓ {len(INDEXES)} индексов")

    # === Expand existing tables for multi-material support ===
    ALTER_STATEMENTS = [
        "ALTER TABLE suppliers ADD COLUMN category TEXT DEFAULT 'carbon'",
        "ALTER TABLE purchases ADD COLUMN material_category TEXT DEFAULT 'carbon'",
        "ALTER TABLE purchases ADD COLUMN unit TEXT DEFAULT 'tons'",
        "ALTER TABLE quality ADD COLUMN material_category TEXT DEFAULT 'carbon'",
        "ALTER TABLE inventory ADD COLUMN material_category TEXT DEFAULT 'carbon'",
        "ALTER TABLE inventory ADD COLUMN shelf_life_days INTEGER",
        "ALTER TABLE inventory ADD COLUMN expiration_date TEXT",
        "ALTER TABLE contracts ADD COLUMN material_category TEXT DEFAULT 'carbon'",
        "ALTER TABLE contracts ADD COLUMN pricing_basis TEXT DEFAULT 'fixed'",
    ]
    for alter in ALTER_STATEMENTS:
        try:
            conn.execute(alter)
        except sqlite3.OperationalError:
            pass  # Column already exists
    conn.commit()

    # Сидируем demo-пользователей
    try:
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        demo_users = [
            ("admin", pwd_context.hash("admin123"), "admin", "Администратор"),
            ("analyst", pwd_context.hash("analyst123"), "analyst", "Аналитик"),
            ("viewer", pwd_context.hash("viewer123"), "viewer", "Наблюдатель"),
        ]
        cur.executemany(
            "INSERT OR IGNORE INTO users (username, password_hash, role, display_name) VALUES (?, ?, ?, ?)",
            demo_users,
        )
        conn.commit()
        print(f"\n✓ Demo-пользователи: {len(demo_users)} записей")
    except ImportError:
        print("\n⚠ passlib не установлен, demo-пользователи не добавлены")

    # Импортируем данные
    print("\nИмпорт данных...")
    total_rows = 0
    for table_name, csv_file in TABLES.items():
        csv_path = SAMPLE_DIR / csv_file
        if not csv_path.exists():
            print(f"  ⚠ {csv_file} не найден, пропуск")
            continue

        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.reader(f, delimiter=";")
            headers = next(reader)
            rows = list(reader)

        if not rows:
            print(f"  ⚠ {csv_file} пустой")
            continue

        # Определяем типы столбцов
        col_types = []
        for i in range(len(headers)):
            col_values = [row[i] if i < len(row) else "" for row in rows]
            col_types.append(detect_type(col_values))

        # Вставляем данные
        placeholders = ",".join(["?" for _ in headers])
        insert_sql = f"INSERT INTO {table_name} ({','.join(headers)}) VALUES ({placeholders})"

        inserted = 0
        for row in rows:
            # Дополняем строку до нужной длины
            while len(row) < len(headers):
                row.append("")
            # Парсим значения
            parsed = [parse_csv_value(row[i], col_types[i]) for i in range(len(headers))]
            try:
                cur.execute(insert_sql, parsed)
                inserted += 1
            except Exception as e:
                print(f"  ⚠ Ошибка в {csv_file}: {e}")

        total_rows += inserted
        print(f"  ✓ {table_name}: {inserted} строк ({csv_file})")

    conn.commit()

    # Проверяем количество записей
    print("\nПроверка данных:")
    for table_name in TABLES:
        cur.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cur.fetchone()[0]
        print(f"  {table_name}: {count} записей")

    print(f"\n✓ Всего импортировано: {total_rows} строк")
    print(f"✓ БД создана: {DB_PATH}")

    conn.close()


if __name__ == "__main__":
    create_database()

    # Авто-генерация модели данных
    print("\n" + "=" * 50)
    print("Генерация модели данных...")
    print("=" * 50)
    from generate_data_model import main as generate_model
    generate_model()
