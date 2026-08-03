"""
Авто-генерация модели данных из SQLite БД.
Читает реальную схему через PRAGMA, генерирует:
  - Mermaid ER-диаграмму
  - Интерактивный HTML (d3.js)
  - Markdown описание таблиц
  - JSON-схему

Запуск: python scripts/generate_data_model.py
"""
import sqlite3
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent.parent / "pitch_bi.db"
OUTPUT_DIR = Path(__file__).parent.parent / "docs" / "data-model"

# Русские описания таблиц (бизнес-контекст)
TABLE_DESCRIPTIONS = {
    "purchases": "История закупок сырья — основной датасет для аналитики закупок",
    "quality": "Результаты лабораторного анализа качества каждой поставки",
    "suppliers": "Справочник поставщиков сырья (единственный для всех типов)",
    "market_prices": "Рыночные котировки пека для сравнения с нашими закупками",
    "production_plan": "План производства алюминия и потребности в пеке",
    "contracts": "Рамочные и разовые контракты с поставщиками",
    "inventory": "Остатки сырья на складах по площадкам",
    "logistics": "Трекинг доставки каждой партии",
    "budget_plan": "Годовой бюджет закупок по категориям и площадкам",
    "contract_pricing_formulas": "Формулы ценообразования в контрактах (базовая цена + индексация + премии)",
    "petroleum_coke": "Закупки нефтяного кокса (вторичное сырьё для анодов)",
    "lme_prices": "Котировки LME — биржевые цены алюминия",
    "production_log": "Журнал инцидентов производства (брак, простои, рекламации)",
    "global_trade_flows": "Мировые торговые потоки сырья",
    "exchange_rates": "Курсы валют (RUB/USD, RUB/CNY)",
    "baaninfo_prices": "Котировки BaanInfo — аналитика рынка пека",
    "argus_prices": "Котировки Argus — международные цены на углеводородное сырьё",
    "bauxite": "Бокситы — исходная руда для производства глинозёма",
    "alumina": "Глинозём (Al₂O₃) — промежуточный продукт перед электролизом",
    "anodes": "Сangganоды — расходный материал для электролизных ванн",
    "oil_products": "Нефтепродукты (мазут, солярка) — энергетическое сырьё",
    "coal": "Уголь коксующийся и уголь для энергетики",
    "gas_contracts": "Контракты на газ — энергоснабжение производств",
    "energy_contracts": "Контракты на электроэнергию — тарифы и объёмы",
    "energy_consumption": "Потребление энергоресурсов по площадкам",
    "caustic_soda": "Едкий натр (NaOH) — реагент для переработки бокситов",
    "cryolite_fluorides": "Криолит и фториды — электролитная ванна",
    "ligature": "Лигатура (сплавы алюминия) — добавки в расплав",
    "flux_additives": "Флюсы и присадки — рафинирующие добавки",
    "refractory": "Огнеупорные материалы — футеровка электролизных ванн",
    "opponents": "Каталог оппонентов для переговоров (Digital Twin)",
    "negotiations": "Журнал переговоров с поставщиками",
    "audio_recordings": "Аудиозаписи переговоров для NLP-анализа",
    "transcripts": "Транскрипции аудиозаписей",
    "transcript_segments": "Сегменты транскрипции (по спикерам и временным меткам)",
    "opponent_profiles": "NLP-профили оппонентов (стиль, тактики, слабости)",
    "negotiation_strategies": "Рекомендуемые стратегии переговоров",
    "simulation_sessions": "Сессии тренировки с AI-оппонентом",
}

# Русские описания полей
FIELD_DESCRIPTIONS = {
    # purchases
    "purchase_id": "Уникальный идентификатор закупки",
    "date": "Дата",
    "supplier_id": "ID поставщика (внешний ключ)",
    "supplier_name": "Название поставщика",
    "material_grade": "Марка/тип материала",
    "volume_tons": "Объём, тонн",
    "price_per_ton": "Цена за тонну",
    "currency": "Валюта (RUB/USD/CNY)",
    "total_cost": "Общая стоимость",
    "delivery_date": "Фактическая дата поставки",
    "planned_delivery_date": "Плановая дата поставки",
    "contract_id": "Номер контракта (внешний ключ)",
    "transport_type": "Тип транспорта (ж/д, авто, море)",
    "incoterm": "Условия поставки (Incoterms)",
    "warehouse": "Склад получения",
    "plant": "Площадка получения",
    "status": "Статус (delivered/cancelled/pending)",
    "notes": "Комментарии",
    # quality
    "analysis_date": "Дата анализа",
    "softening_temp_c": "Температура размягчения, °C",
    "ash_content_pct": "Зольность, %",
    "carbon_content_pct": "Содержание углерода, %",
    "toluene_insolubles_pct": "Нерастворимые в толуоле, %",
    "quinoline_insolubles_pct": "Нерастворимые в хинолине, %",
    "density_g_cm3": "Плотность, г/см³",
    "moisture_pct": "Влажность, %",
    "sulfur_pct": "Содержание серы, %",
    "metanthracene_pct": "Метилантрацен, %",
    "pass_tu": "Соответствие ТУ (1=да, 0=нет)",
    "tu_number": "Номер ТУ/ГОСТ",
    "lab_name": "Название лаборатории",
    "non_conformance_note": "Описание несоответствия",
    # suppliers
    "name": "Название",
    "country": "Страна",
    "city": "Город",
    "production_capacity_tons_year": "Производственная мощность, тонн/год",
    "reliability_score": "Индекс надёжности (0-100)",
    "payment_terms_days": "Отсрочка платежа, дней",
    "quality_rating": "Средний балл качества (0-5)",
    "certifications": "Сертификаты (через |)",
    "contact_person": "Контактное лицо",
    "contact_email": "Email",
    "contract_types": "Типы контрактов",
    "is_active": "Активен ли поставщик (1=да, 0=нет)",
    # market_prices
    "region": "Регион котировки",
    "grade": "Марка",
    "price_usd_per_mt": "Цена USD за метрическую тонну",
    "price_rub_per_ton": "Цена RUB за тонну",
    "source": "Источник котировки",
    "basis": "База поставки",
    # production_plan
    "month": "Месяц (YYYY-MM)",
    "aluminum_output_tons": "План выпуска алюминия, тонн",
    "anode_consumption_factor": "Коэффициент расхода анодов",
    "pitch_content_in_anode_pct": "Содержание пека в аноде, %",
    "pitch_demand_tons": "Потребность в пеке, тонн",
    "actual_pitch_consumed_tons": "Фактически израсходовано пека, тонн",
    "efficiency_pct": "Коэффициент эффективности, %",
    # contracts
    "date_signed": "Дата подписания",
    "date_start": "Дата начала действия",
    "date_end": "Дата окончания действия",
    "volume_tons": "Объём по контракту, тонн",
    "payment_terms_days": "Условия оплаты, дней",
    "delivery_schedule": "График поставок",
    "quality_requirements": "Требования к качеству",
    "penalty_clause": "Штрафные санкции",
    # inventory
    "material_type": "Тип материала",
    "min_safety_stock_tons": "Минимальный запас, тонн",
    "max_capacity_tons": "Максимальная вместимость, тонн",
    "days_of_stock": "Запас в днях",
    "shelf_life_days": "Срок хранения, дней",
    "expiration_date": "Дата истечения срока",
    # logistics
    "ship_date": "Дата отгрузки",
    "current_status": "Текущий статус",
    "eta_date": "Ожидаемая дата прибытия",
    "actual_arrival_date": "Фактическая дата прибытия",
    "transporter": "Перевозчик",
    "transport_number": "Номер транспорта",
    "deviation_days": "Отклонение, дней",
    "deviation_reason": "Причина отклонения",
    # budget_plan
    "year": "Год",
    "quarter": "Квартал",
    "category": "Категория расходов",
    "planned_volume_tons": "Плановый объём, тонн",
    "planned_amount_rub": "Плановая сумма, RUB",
    # contract_pricing_formulas
    "formula_id": "Уникальный ID формулы",
    "formula_type": "Тип формулы (fixed/indexed/blended)",
    "base_price_component": "Базовая компонента цены",
    "base_price_value": "Значение базовой цены",
    "indexation_method": "Метод индексации",
    "indexation_index": "Индекс индексации (LME, Argus, ...)",
    "indexation_frequency": "Периодичность индексации",
    "premium_or_discount": "Премия/скидка, абсолютная",
    "premium_pct": "Премия/скидка, %",
    "volume_discount_threshold_tons": "Порог объёмной скидки, тонн",
    "volume_discount_pct": "Объёмная скидка, %",
    "penalty_per_day_pct": "Пеня за просрочку, %/день",
    "logistics_included": "Логистика включена (да/нет)",
    "logistics_cost_per_ton": "Стоимость логистики, RUB/тонна",
    "currency_hedge": "Хеджирование валюты",
    "valid_from": "Действует с",
    "valid_to": "Действует по",
    # petroleum_coke
    "coke_id": "Уникальный ID закупки кокса",
    "coke_type": "Тип кокса (fuel/calcined/green)",
    "sulfur_pct": "Содержание серы, %",
    "volatile_matter_pct": "Летучие вещества, %",
    "real_density": "Истинная плотность",
    "cte_coefficient": "Коэффициент теплового расширения",
    # lme_prices
    "metal": "Металл (Al, Cu, ...)",
    "contract_month": "Месяц контракта",
    "price_usd_per_ton": "Цена USD за тонну",
    "exchange": "Биржа",
    "price_type": "Тип цены (cash/3month)",
    "open_interest": "Открытый интерес",
    # production_log
    "incident_id": "Уникальный ID инцидента",
    "line": "Производственная линия",
    "shift": "Смена",
    "incident_type": "Тип инцидента (defect/downtime/quality)",
    "severity": "Серьёзность (low/medium/high/critical)",
    "description": "Описание",
    "root_cause": "Корневая причина",
    "pitch_grade": "Марка пека (если связана)",
    "downtime_hours": "Простой, часов",
    "defect_tons": "Брак, тонн",
    "corrective_action": "Корректирующее действие",
    "resolved_date": "Дата урегулирования",
    # global_trade_flows
    "source_country": "Страна-источник",
    "dest_country": "Страна назначения",
    "material": "Материал",
    # exchange_rates
    "currency_pair": "Валютная пара (RUB/USD)",
    "rate": "Курс",
    # baaninfo_prices / argus_prices
    "product": "Продукт",
    "assessment": "Оценка (Argus-specific)",
    # bauxite
    "deposit": "Месторождение",
    "Al2O3_pct": "Содержание Al₂O₃, %",
    "SiO2_pct": "Содержание SiO₂, %",
    "Fe2O3_pct": "Содержание Fe₂O₃, %",
    "TiO2_pct": "Содержание TiO₂, %",
    # alumina
    "grade": "Марка",
    "Na2O_pct": "Содержание Na₂O, %",
    "LOI_pct": "Потери при прокаливании, %",
    # anodes
    "anode_type": "Тип анода",
    "recipe_id": "ID рецептуры",
    "coke_consumption_tons": "Расход кокса, тонн",
    "pitch_consumption_tons": "Расход пека, тонн",
    "baking_cost": "Стоимость обжига",
    "quality_grade": "Группа качества",
    "production_date": "Дата производства",
    # oil_products
    "product_type": "Тип нефтепродукта",
    "density": "Плотность",
    "flash_point": "Температура вспышки",
    # coal
    "coal_type": "Тип угля",
    "calorific_value_kcal": "Теплота сгорания, ккал",
    # gas_contracts
    "tariff_per_m3": "Тариф за м³",
    "volume_m3": "Объём, м³",
    "heating_value": "Теплотворная способность",
    "pressure_mpa": "Давление, МПа",
    # energy_contracts
    "tariff_per_mwh": "Тариф за МВт·ч",
    "peak_offpeak_ratio": "Соотношение пик/полупик",
    "capacity_mw": "Мощность, МВт",
    "voltage_class": "Класс напряжения",
    # energy_consumption
    "plant_id": "ID площадки",
    "electricity_mwh": "Электроэнергия, МВт·ч",
    "gas_m3": "Газ, м³",
    "fuel_tons": "Топливо, тонн",
    "production_volume": "Объём производства",
    "intensity_kwh_per_ton": "Энергоёмкость, кВт·ч/тонна",
    # caustic_soda
    "NaOH_concentration_pct": "Концентрация NaOH, %",
    "purity_pct": "Чистота, %",
    # cryolite_fluorides
    "material_type": "Тип материала (cryolite/aluminum_fluoride)",
    # ligature
    "alloy_element": "Легирующий элемент",
    # flux_additives
    # refractory
    "lifespan_hours": "Срок службы, часов",
    "temperature_rating": "Рабочая температура, °C",
    # opponents
    "role": "Должность/роль",
    "company": "Компания",
    "contact_info": "Контактная информация",
    "created_at": "Дата создания записи",
    # negotiations
    "opponent_id": "ID оппонента (внешний ключ)",
    "topic": "Тема переговоров",
    "our_goals": "Наши цели",
    "outcome": "Исход переговоров",
    "audio_file_path": "Путь к аудиофайлу",
    # audio_recordings
    "negotiation_id": "ID переговоров (внешний ключ)",
    "file_path": "Путь к файлу",
    "duration_sec": "Длительность, секунды",
    "format": "Формат аудио",
    "transcription_status": "Статус транскрипции",
    # transcripts
    "recording_id": "ID записи (внешний ключ)",
    "text": "Полный текст",
    "language": "Язык",
    "word_count": "Количество слов",
    # transcript_segments
    "transcript_id": "ID транскрипции (внешний ключ)",
    "speaker": "Спикер",
    "start_time": "Время начала, сек",
    "end_time": "Время окончания, сек",
    "sentiment": "Тональность (positive/negative/neutral)",
    # opponent_profiles
    "negotiation_style": "Стиль ведения переговоров",
    "pressure_tactics": "Тактики давления",
    "weaknesses": "Слабые стороны",
    "strengths": "Сильные стороны",
    "communication_patterns": "Паттерны коммуникации",
    "risk_tolerance": "Тolerantность к рискам",
    "updated_at": "Дата обновления записи",
    # negotiation_strategies
    "scenario": "Сценарий",
    "recommended_approach": "Рекомендуемый подход",
    "dos_and_donts": "Что делать / чего избегать",
    "opening_lines": "Вступительные фразы",
    "concessions_strategy": "Стратегия уступок",
    # simulation_sessions
    "user_id": "ID пользователя",
    "messages": "Сообщения сессии (JSON)",
    "score": "Оценка (0-100)",
    "feedback": "Обратная связь",
    # achievements
    "achievement_type": "Тип достижения",
    "achievement_name": "Название достижения",
    "description": "Описание",
    "points": "Баллы",
    "unlocked_at": "Дата разблокировки",
    # user_levels
    "level": "Уровень",
    "experience": "Опыт",
    "total_sessions": "Всего сессий",
    "total_score": "Общий балл",
}


def get_schema(db_path: Path) -> dict:
    """Читает реальную схему SQLite через PRAGMA."""
    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()

    # Получаем список таблиц
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    tables = [row[0] for row in cur.fetchall()]

    schema = {}
    for table in tables:
        cur.execute(f"PRAGMA table_info({table})")
        columns = []
        for col in cur.fetchall():
            columns.append({
                "cid": col[0],
                "name": col[1],
                "type": col[2],
                "notnull": col[3],
                "default_value": col[4],
                "pk": col[5],
            })

        # Получаем Foreign Keys
        cur.execute(f"PRAGMA foreign_key_list({table})")
        fks = []
        for fk in cur.fetchall():
            fks.append({
                "from": fk[3],
                "table": fk[2],
                "to": fk[4],
            })

        # Количество записей
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        row_count = cur.fetchone()[0]

        schema[table] = {
            "columns": columns,
            "foreign_keys": fks,
            "row_count": row_count,
            "description": TABLE_DESCRIPTIONS.get(table, ""),
        }

    conn.close()
    return schema


def detect_relationships(schema: dict) -> list:
    """Определяет связи между таблицами на основе FK и имён колонок."""
    relationships = []

    for table, info in schema.items():
        for fk in info["foreign_keys"]:
            relationships.append({
                "from_table": table,
                "from_column": fk["from"],
                "to_table": fk["table"],
                "to_column": fk["to"],
                "type": "FK",
            })

    # Фильтруем связи, ссылающиеся на несуществующие таблицы
    relationships = [r for r in relationships if r["to_table"] in schema]

    # Дополнительные логические связи по именам
    logical_pairs = [
        ("purchases", "purchase_id", "quality", "purchase_id", "1:1"),
        ("purchases", "purchase_id", "logistics", "purchase_id", "1:1"),
        ("purchases", "plant", "production_plan", "plant", "N:1"),
        ("market_prices", "date", "lme_prices", "date", "M:N (логическая)"),
        ("quality", "date", "production_log", "date", "M:N (логическая)"),
    ]

    existing = {(r["from_table"], r["from_column"], r["to_table"]) for r in relationships}
    for from_t, from_c, to_t, to_c, rel_type in logical_pairs:
        if (from_t, from_c, to_t) not in existing and (to_t, to_c, from_t) not in existing:
            if from_t in schema and to_t in schema:
                relationships.append({
                    "from_table": from_t,
                    "from_column": from_c,
                    "to_table": to_t,
                    "to_column": to_c,
                    "type": rel_type,
                })

    return relationships


def generate_mermaid(schema: dict, relationships: list) -> str:
    """Генерирует Mermaid ER-диаграмму."""
    lines = ["erDiagram"]

    for table, info in schema.items():
        lines.append(f"    {table} {{")
        for col in info["columns"]:
            col_type = col["type"] or "TEXT"
            # Упрощаем типы для Mermaid
            if "INT" in col_type.upper():
                m_type = "INT"
            elif "REAL" in col_type.upper() or "FLOAT" in col_type.upper() or "DOUBLE" in col_type.upper():
                m_type = "REAL"
            elif "BLOB" in col_type.upper():
                m_type = "BLOB"
            else:
                m_type = "TEXT"

            # Обозначения
            markers = []
            if col["pk"]:
                markers.append("PK")
            if col["notnull"]:
                markers.append("NOT NULL")
            if col["default_value"]:
                markers.append(f"DEFAULT {col['default_value']}")

            marker_str = f" {' '.join(markers)}" if markers else ""
            desc = FIELD_DESCRIPTIONS.get(col["name"], "")
            comment = f' "{desc}"' if desc else ""
            lines.append(f"        {m_type} {col['name']}{marker_str}{comment}")
        lines.append("    }")

    # Связи
    for rel in relationships:
        if rel["type"] == "FK":
            # FK-связи
            lines.append(f'    {rel["to_table"]} ||--o{{ {rel["from_table"]} : "{rel["from_column"]}"')
        elif rel["type"] == "1:1":
            lines.append(f'    {rel["from_table"]} ||--o| {rel["to_table"]} : "{rel["from_column"]}"')
        elif "N:1" in rel["type"]:
            lines.append(f'    {rel["to_table"]} ||--o{{ {rel["from_table"]} : "{rel["from_column"]}"')

    return "\n".join(lines)


def generate_html(schema: dict, relationships: list) -> str:
    """Генерирует интерактивный HTML с визуализацией ER-диаграммы."""
    # Группируем таблицы по категориям
    categories = {
        "MVP (Закупки)": ["purchases", "quality", "suppliers", "market_prices", "production_plan", "contracts"],
        "Post-MVP (Операции)": ["inventory", "logistics", "budget_plan", "contract_pricing_formulas", "petroleum_coke"],
        "Внешние данные": ["exchange_rates", "baaninfo_prices", "argus_prices", "lme_prices", "global_trade_flows"],
        "Производство": ["production_log", "bauxite", "alumina", "anodes"],
        "Энергетика": ["oil_products", "coal", "gas_contracts", "energy_contracts", "energy_consumption"],
        "Химреагенты": ["caustic_soda", "cryolite_fluorides", "ligature", "flux_additives", "refractory"],
        "Переговоры (Digital Twin)": ["opponents", "negotiations", "audio_recordings", "transcripts", "transcript_segments", "opponent_profiles", "negotiation_strategies", "simulation_sessions"],
    }

    # Подготовка данных для JSON
    nodes = []
    for table, info in schema.items():
        cat = "Прочее"
        for cat_name, tables in categories.items():
            if table in tables:
                cat = cat_name
                break

        nodes.append({
            "id": table,
            "label": table,
            "category": cat,
            "columns": [c["name"] for c in info["columns"]],
            "column_types": {c["name"]: c["type"] for c in info["columns"]},
            "pk": [c["name"] for c in info["columns"] if c["pk"]],
            "row_count": info["row_count"],
            "description": info["description"],
        })

    links = []
    for rel in relationships:
        links.append({
            "source": rel["from_table"],
            "target": rel["to_table"],
            "sourceField": rel["from_column"],
            "targetField": rel["to_column"],
            "type": rel["type"],
        })

    # Читаем HTML-шаблон и подставляем данные
    template_path = Path(__file__).parent.parent / "docs" / "data-model" / "er-diagram.template.html"
    html_template = template_path.read_text(encoding="utf-8")

    html = html_template.replace("%%NODES%%", json.dumps(nodes, ensure_ascii=False))
    html = html.replace("%%LINKS%%", json.dumps(links, ensure_ascii=False))

    return html


def generate_markdown(schema: dict, relationships: list) -> str:
    """Генерирует Markdown-описание всех таблиц."""
    lines = [
        "---",
        "title: Описание данных GenBI",
        f"generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "tags: [data, schema, documentation]",
        "---",
        "",
        "# Описание данных GenBI",
        "",
        f"**Всего таблиц:** {len(schema)}  ",
        f"**Всего записей:** {sum(info['row_count'] for info in schema.values())}  ",
        f"**Связей:** {len(relationships)}",
        "",
        "## Содержание",
        "",
    ]

    # TOC
    for table in sorted(schema.keys()):
        lines.append(f"- [{table}](#{table})")
    lines.append("")

    # Таблицы
    for table in sorted(schema.keys()):
        info = schema[table]
        lines.append(f"## {table}")
        lines.append("")
        if info["description"]:
            lines.append(f"**{info['description']}**")
            lines.append("")
        lines.append(f"- **Записей:** {info['row_count']}")
        lines.append(f"- **Полей:** {len(info['columns'])}")
        if info["foreign_keys"]:
            fk_str = ", ".join(f"`{fk['from']} → {fk['table']}.{fk['to']}`" for fk in info["foreign_keys"])
            lines.append(f"- **Внешние ключи:** {fk_str}")
        lines.append("")

        # Таблица полей
        lines.append("| Поле | Тип | Описание | PK | NOT NULL |")
        lines.append("|------|-----|----------|:--:|:--------:|")
        for col in info["columns"]:
            desc = FIELD_DESCRIPTIONS.get(col["name"], "")
            pk = "✓" if col["pk"] else ""
            nn = "✓" if col["notnull"] else ""
            lines.append(f"| `{col['name']}` | {col['type'] or 'TEXT'} | {desc} | {pk} | {nn} |")
        lines.append("")

    # Связи
    lines.append("## Связи между таблицами")
    lines.append("")
    lines.append("| От | К полю | К таблице | К полю | Тип |")
    lines.append("|-----|--------|-----------|--------|-----|")
    for rel in relationships:
        lines.append(f"| `{rel['from_table']}` | `{rel['from_column']}` | `{rel['to_table']}` | `{rel['to_column']}` | {rel['type']} |")
    lines.append("")

    return "\n".join(lines)


def generate_json_schema(schema: dict, relationships: list) -> dict:
    """Генерирует JSON-схему."""
    return {
        "version": datetime.now().strftime("%Y-%m-%d"),
        "tables": {
            table: {
                "description": info["description"],
                "row_count": info["row_count"],
                "columns": {
                    col["name"]: {
                        "type": col["type"] or "TEXT",
                        "pk": bool(col["pk"]),
                        "notnull": bool(col["notnull"]),
                        "default": col["default_value"],
                        "description": FIELD_DESCRIPTIONS.get(col["name"], ""),
                    }
                    for col in info["columns"]
                },
                "foreign_keys": info["foreign_keys"],
            }
            for table, info in schema.items()
        },
        "relationships": relationships,
    }


def main():
    if not DB_PATH.exists():
        print(f"БД не найдена: {DB_PATH}")
        print("Сначала запустите: python scripts/create_full_db.py")
        return

    print(f"Чтение схемы из {DB_PATH}...")
    schema = get_schema(DB_PATH)
    print(f"  Найдено {len(schema)} таблиц")

    relationships = detect_relationships(schema)
    print(f"  Определено {len(relationships)} связей")

    # Создаём директорию
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Mermaid
    mermaid = generate_mermaid(schema, relationships)
    (OUTPUT_DIR / "er-diagram.mmd").write_text(mermaid, encoding="utf-8")
    print(f"  ✓ Mermaid: {OUTPUT_DIR / 'er-diagram.mmd'}")

    # 2. HTML
    html = generate_html(schema, relationships)
    (OUTPUT_DIR / "er-diagram.html").write_text(html, encoding="utf-8")
    print(f"  ✓ HTML: {OUTPUT_DIR / 'er-diagram.html'}")

    # 3. Markdown
    md = generate_markdown(schema, relationships)
    (OUTPUT_DIR / "data-description.md").write_text(md, encoding="utf-8")
    print(f"  ✓ Markdown: {OUTPUT_DIR / 'data-description.md'}")

    # 4. JSON
    json_schema = generate_json_schema(schema, relationships)
    (OUTPUT_DIR / "schema.json").write_text(
        json.dumps(json_schema, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"  ✓ JSON: {OUTPUT_DIR / 'schema.json'}")

    print(f"\n✓ Модель данных сгенерирована в {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
