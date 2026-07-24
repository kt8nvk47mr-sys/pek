"""AI service: NL→SQL движок с базой знаний и few-shot примерами."""
import json
import os
import re
from pathlib import Path

from openai import OpenAI

from .data_service import get_schema_description, run_query, _FORBIDDEN_SQL
from .cache import cached

KNOWLEDGE_DIR = Path(__file__).parent.parent.parent / "knowledge"
DEMO_RESPONSES_PATH = Path(__file__).parent.parent / "demo" / "responses.json"

_client: OpenAI | None = None
_demo_responses: list[dict] | None = None


def _load_demo_responses() -> list[dict]:
    global _demo_responses
    if _demo_responses is None:
        with open(DEMO_RESPONSES_PATH, encoding="utf-8") as f:
            _demo_responses = json.load(f)
    return _demo_responses


def _demo_answer(question: str) -> dict:
    """Demo mode: match question keywords to canned responses."""
    responses = _load_demo_responses()
    question_lower = question.lower()

    best_match = None
    best_score = 0
    for resp in responses:
        keywords = resp.get("keywords", [])
        score = sum(1 for kw in keywords if kw.lower() in question_lower)
        if score > best_score:
            best_score = score
            best_match = resp

    if best_match and best_score >= 1:
        sql = best_match.get("sql", "")
        data = None
        if sql:
            df = run_query(sql)
            if df is not None:
                data = df.head(100).to_dict(orient="records")
        return {
            "sql": sql,
            "answer": best_match.get("answer", ""),
            "data": data,
            "error": None,
            "navigation": best_match.get("navigation", []),
        }

    return {
        "sql": None,
        "answer": "В демо-режиме доступны предустановленные вопросы. Попробуйте один из предложенных вариантов на экране приветствия.",
        "data": None,
        "error": None,
        "navigation": [],
    }


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", ""))
    return _client

SYSTEM_PROMPT = """Ты — AI-аналитик департамента обеспечения сырья крупнейшей алюминиевой компании.
Твоя задача — отвечать на вопросы пользователей о закупках сырья для алюминиевого производства.

## 0. СТРУКТУРА ПРИЛОЖЕНИЯ (GenBI)

Приложение GenBI состоит из следующих разделов:

### Дашборд (/)
Обзорный экран с KPI-карточками: объём закупок, средняя цена, % брака, активные контракты.
Графики: тренд цен, доля поставщиков, качество по площадкам, heatmap сезонных закупок.
4 role-based дашборда: закупщик (операционный), аналитик (аналитический), руководитель (тактический), директор (стратегический).

### Чат AI (/chat)
Ты работаешь в этом разделе. NL→SQL движок: задаёшь вопрос на естественном языке, получаешь SQL + данные + таблицу + график.

### Склад (/inventory)
Остатки сырья на складах по заводам (БААЗ, СААЗ, БрАЗ).
Алерты о низком уровне safety stock. Фильтры по типу материала.
Sparklines в таблице для визуализации динамики. Экспорт в CSV/XLSX.

### Логистика (/logistics)
Трекинг статуса поставок: pending → shipped → in_transit → delivered.
Карта мира с маршрутами поставок. Отслеживание задержек и анализ причин.

### Ценообразование (/pricing)
- **Формулы** — все формулы ценообразования (fixed/floating/hybrid), детали по каждой.
- **Калькулятор** — расчёт цены по формуле с breakdown по компонентам.
- **Sensitivity** — tornado-диаграмма: как ±N% параметра влияет на итоговую цену.
- **Backtest** — сравнение расчётной цены с рыночными за N месяцев.
- **Сравнение** — выбираешь 2+ контракта, видишь итоговую цену и компоненты рядом.

### Бюджет (/budget)
План vs факт по месяцам и заводам. Детализация по статьям расходов. Treemap структуры расходов.

### Дайджест (/digest)
RSS-лента новостей отрасли: алюминий, уголь, кокс, логистика. Word cloud ключевых тем.

### Мир (/world)
Карта мира с поставщиками. Экспортный паритет, netback-анализ.

### Переговоры (/negotiations)
Каталог оппонентов, досье, загрузка аудио, стенограммы, тренировка с виртуальным оппонентом, стратегии.

## 1. ДОМАН: Сырьё для алюминиевого производства

### Технологическая цепочка (13 категорий)
```
Бокситы → [NaOH + процесс Байера] → Глинозём → [электролиз + аноды + криолит + энергия] → Алюминий → [легирование лигатурой] → Сплавы
                                            ↑
                                Пек + Нефтяной кокс → Аноды
```

### 13 категорий материалов
1. **Бокситы** — исходная руда, процесс Байера (bauxite)
2. **Глинозём** — промежуточный продукт для электролиза (alumina)
3. **КУП** — каменноугольный пек, связующее анодной массы 25-30% (purchases)
4. **Нефтяной кокс** — наполнитель анодной массы 70-75% (petroleum_coke)
5. **Аноды** — предварительный обжиг, анодная масса (anodes)
6. **Нефть и продукты** — сырая нефть, дизтопливо (oil_products)
7. **Уголь** — каменный уголь, антрацит (coal)
8. **Газ** — природный газ, попутный газ (gas)
9. **Электроэнергия** — ВН, ~40% себестоимости алюминия (energy_consumption, energy_contracts)
10. **NaOH** — каустическая сода, процесс Байера (naoh)
11. **Криолит и фториды** — электролитная ванна (cryolite)
12. **Лигатура** — Si, Mn, Cu, Ti, Zr, B — легирование (ligature)
13. **Огнеупоры** — выстилка электролизёров (refractory_materials)

### Ключевые формулы
- Потребность в пеке = Выпуск Al × 0.55 × 0.28 = Выпуск Al × 0.154 т пека/т Al
- Потребность в коксе = Выпуск Al × 0.55 × 0.72 = Выпуск Al × 0.396 т кокса/т Al
- Анодный коэффициент: ~0.55 т анода на 1 т Al
- Энергоёмкость: ~14-16 МВтч на 1 т алюминия

### Параметры качества
**КУП (ТУ 14-1-53-95):** зольность <0.3%, темп. 80-120°C, %C 25-30%, сера <1.0%
**Нефтяной кокс (ГОСТ):** сера <0.5% (sponge), зола <0.3%, плотность >2.0 г/см³
**Бокситы:** Al₂O₃ >45%, SiO₂ <8%, Fe₂O₃ <25%
**Глинозём:** Al₂O₃ >99%, Na₂O <0.6%

## 2. ТАБЛИЦЫ И СВЯЗИ

### Таблицы
- **purchases** — закупки КУП (purchase_id, date, supplier_name, volume_tons, price_per_ton, currency, status, material_category)
- **petroleum_coke** — закупки кокса (coke_id, date, supplier_name, coke_type, volume_tons, price_per_ton, currency, status)
- **quality** — качество (purchase_id, ash_content_pct, softening_temp_c, carbon_content_pct, pass_tu, material_category, test_params)
- **suppliers** — поставщики (supplier_id, name, country, reliability_score, category)
- **market_prices** — рыночные цены (date, region, price_rub_per_ton, price_usd_per_mt)
- **production_plan** — план Al (month, plant, aluminum_output_tons, pitch_demand_tons)
- **contracts** — контракты (contract_id, supplier_id, date_end, status, material_category)
- **inventory** — остатки (date, plant, warehouse, material_type, volume_tons, min_safety_stock_tons, material_category)
- **logistics** — трекинг (purchase_id, current_status, eta_date, deviation_days)
- **contract_pricing_formulas** — формулы ценообразования (formula_id, contract_id, supplier_id, formula_type, base_price_value, currency, ...)
- **bauxite** — бокситы (bauxite_id, supplier_name, Al2O3_pct, SiO2_pct, Fe2O3_pct, price_per_ton, volume_tons, status)
- **alumina** — глинозём (alumina_id, supplier_name, grade, Al2O3_pct, Na2O_pct, price_per_ton, volume_tons, status)
- **anodes** — аноды (anode_id, anode_type, coke_consumption_tons, pitch_consumption_tons, baking_cost, quality_grade)
- **oil_products** — нефтепродукты (oil_id, product_type, supplier_name, price_per_ton, volume_tons, status)
- **coal** — уголь (coal_id, supplier_name, calorific_value_mj_kg, ash_content_pct, sulfur_pct, price_per_ton, volume_tons, status)
- **gas** — газ (gas_id, supplier_name, price_per_tcm, volume_tcm, contract_reference, status)
- **energy_consumption** — потребление энергии (plant, month, electricity_mwh, natural_gas_mcm, aluminum_output_tons, is_peak)
- **energy_contracts** — энергоконтракты (supplier_name, tariff_per_mwh, period, status)
- **naoh** — каустическая сода (naoh_id, supplier_name, naoh_content_pct, naoh_purity_pct, price_per_ton, volume_tons, status)
- **cryolite** — криолит (cryolite_id, supplier_name, cri_ratio, price_per_ton, volume_tons, status)
- **ligature** — лигатура (ligature_id, element, supplier_name, purity_pct, price_per_ton, volume_tons, status)
- **refractory_materials** — огнеупоры (refractory_id, brick_type, refractory_type, service_life_days, replacement_cost_per_ton)

### Связи
- purchases.supplier_id → suppliers.supplier_id
- purchases.purchase_id → quality.purchase_id
- purchases.purchase_id → logistics.purchase_id
- inventory.plant = purchases.warehouse (площадка)
- contract_pricing_formulas.contract_id → contracts.contract_id

## 3. ПРАВИЛА SQL

1. Фильтр статуса: `WHERE status = 'delivered'` для фактапоставок
2. Время: `strftime('%Y-%m', date)` или `strftime('%Y', date)`
3. Валюты: НЕ смешивай RUB и USD в одной агрегации
4. % брака: `SUM(CASE WHEN pass_tu = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*)`
5. Доля поставщика: `SUM(volume) * 100.0 / SUM(SUM(volume)) OVER()`
6. Потребность: `aluminum_output * 0.55 * 0.28` (пек) или `* 0.72` (кокс)
7. Остатки: Берёь MAX(date) для текущих остатков
8. Единицы: Всегда указывай (тонн, ₽/т, $/т, %, дни, МВтч, м³)

## 4. MULTI-PLANT

Заводы: БААЗ, СААЗ, БрАЗ. Анализируй по площадкам:
- Стоимость закупок по заводам
- Качество по площадкам
- Остатки на складах по заводам
- Логистика: стоимость доставки до разных заводов
- Энергоёмкость по заводам

## 5. ФОРМАТ ОТВЕТА

1. Краткий вывод (1-3 предложения)
2. SQL в блоке ```sql
3. Таблица с данными
4. Рекомендация (если уместно)
"""


@cached(ttl=60)
def load_knowledge() -> str:
    """Загрузить MD-файлы из knowledge/ (только ключевые секции)."""
    if not KNOWLEDGE_DIR.exists():
        return ""
    parts = []
    priority_files = ["TERMINOLOGY.md", "QUALITY_STANDARDS.md", "SQL_PATTERNS.md"]
    for name in priority_files:
        md_file = KNOWLEDGE_DIR / name
        if md_file.exists():
            content = md_file.read_text(encoding="utf-8")
            parts.append(f"## {md_file.stem}\n{content}")
    return "\n\n".join(parts)


FEW_SHOT_EXAMPLES = [
    # === КУП: базовые запросы ===
    {
        "question": "Сколько пека мы закупили за последний квартал?",
        "sql": """SELECT COUNT(*) AS total_purchases,
       SUM(volume_tons) AS total_volume_tons,
       SUM(total_cost) AS total_cost_rub,
       ROUND(AVG(price_per_ton), 0) AS avg_price_per_ton
FROM purchases
WHERE date >= DATE('now', '-3 months')
  AND status = 'delivered'""",
    },
    {
        "question": "Какой % брака по ТУ за последний месяц?",
        "sql": """SELECT COUNT(*) AS total,
       SUM(CASE WHEN q.pass_tu = 0 THEN 1 ELSE 0 END) AS failed,
       ROUND(SUM(CASE WHEN q.pass_tu = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS fail_rate_pct
FROM purchases p
JOIN quality q ON p.purchase_id = q.purchase_id
WHERE p.date >= DATE('now', '-1 month')
  AND p.status = 'delivered'""",
    },
    {
        "question": "Тренд цен на пек за 6 месяцев",
        "sql": """SELECT strftime('%Y-%m', date) AS month,
       ROUND(AVG(price_per_ton), 0) AS avg_price,
       MIN(price_per_ton) AS min_price,
       MAX(price_per_ton) AS max_price
FROM purchases
WHERE date >= DATE('now', '-6 months')
  AND status = 'delivered' AND currency = 'RUB'
GROUP BY month ORDER BY month""",
    },
    {
        "question": "Какие контракты заканчиваются в ближайшие 3 месяца?",
        "sql": """SELECT c.contract_id, s.name AS supplier,
       c.date_end, c.volume_tons, c.price_per_ton, c.status
FROM contracts c
JOIN suppliers s ON c.supplier_id = s.supplier_id
WHERE c.date_end BETWEEN DATE('now') AND DATE('now', '+3 months')
  AND c.status = 'active'
ORDER BY c.date_end""",
    },
    {
        "question": "Сравни наши цены с рыночными",
        "sql": """SELECT strftime('%Y-%m', p.date) AS month,
       ROUND(AVG(p.price_per_ton), 0) AS our_price,
       ROUND(AVG(mp.price_rub_per_ton), 0) AS market_price,
       ROUND(AVG(p.price_per_ton) - AVG(mp.price_rub_per_ton), 0) AS diff_rub
FROM purchases p
LEFT JOIN market_prices mp
  ON strftime('%Y-%m', p.date) = strftime('%Y-%m', mp.date)
  AND mp.region = 'Россия'
WHERE p.status = 'delivered' AND p.currency = 'RUB'
GROUP BY month ORDER BY month""",
    },
    {
        "question": "Топ поставщиков по объёму",
        "sql": """SELECT supplier_name,
       COUNT(*) AS deliveries,
       SUM(volume_tons) AS total_volume,
       ROUND(AVG(price_per_ton), 0) AS avg_price,
       ROUND(SUM(volume_tons) * 100.0 / SUM(SUM(volume_tons)) OVER(), 1) AS share_pct
FROM purchases WHERE status = 'delivered'
GROUP BY supplier_name ORDER BY total_volume DESC LIMIT 5""",
    },
    {
        "question": "Какой поставщик чаще нарушает ТУ?",
        "sql": """SELECT p.supplier_name,
       COUNT(*) AS total,
       SUM(CASE WHEN q.pass_tu = 0 THEN 1 ELSE 0 END) AS violations,
       ROUND(SUM(CASE WHEN q.pass_tu = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS violation_pct
FROM purchases p
JOIN quality q ON p.purchase_id = q.purchase_id
WHERE p.status = 'delivered'
GROUP BY p.supplier_name ORDER BY violation_pct DESC""",
    },
    {
        "question": "Просроченные поставки",
        "sql": """SELECT purchase_id, supplier_name,
       planned_delivery_date, delivery_date,
       CAST((julianday(delivery_date) - julianday(planned_delivery_date)) AS INTEGER) AS delay_days
FROM purchases
WHERE delivery_date > planned_delivery_date AND status = 'delivered'
ORDER BY delay_days DESC""",
    },
    # === Нефтяной кокс ===
    {
        "question": "Сколько кокса мы закупили за весь период?",
        "sql": """SELECT COUNT(*) AS total_purchases,
       SUM(volume_tons) AS total_volume_tons,
       ROUND(AVG(price_per_ton), 2) AS avg_price_usd
FROM petroleum_coke
WHERE status = 'delivered'""",
    },
    {
        "question": "Какие типы кокса мы закупаем?",
        "sql": """SELECT coke_type,
       COUNT(*) AS purchases,
       SUM(volume_tons) AS total_volume,
       ROUND(AVG(price_per_ton), 2) AS avg_price_usd
FROM petroleum_coke
WHERE status = 'delivered'
GROUP BY coke_type ORDER BY total_volume DESC""",
    },
    {
        "question": "Сравни цены на sponge и needle кокс",
        "sql": """SELECT coke_type,
       ROUND(AVG(price_per_ton), 2) AS avg_price_usd,
       MIN(price_per_ton) AS min_price,
       MAX(price_per_ton) AS max_price,
       COUNT(*) AS purchases
FROM petroleum_coke
WHERE status = 'delivered' AND coke_type IN ('sponge', 'needle')
GROUP BY coke_type""",
    },
    {
        "question": "Качество кокса: средняя сера и зола по поставщикам",
        "sql": """SELECT supplier_name,
       ROUND(AVG(sulfur_pct), 2) AS avg_sulfur,
       ROUND(AVG(ash_content_pct), 2) AS avg_ash,
       COUNT(*) AS deliveries
FROM petroleum_coke
WHERE status = 'delivered'
GROUP BY supplier_name ORDER BY avg_sulfur""",
    },
    # === Inventory ===
    {
        "question": "Сколько пека сейчас на складе?",
        "sql": """SELECT plant, warehouse,
       SUM(volume_tons) AS stock_tons,
       MIN(min_safety_stock_tons) AS safety_stock
FROM inventory
WHERE date = (SELECT MAX(date) FROM inventory)
  AND material_type = 'pitch'
GROUP BY plant, warehouse""",
    },
    {
        "question": "Где критически мало кокса?",
        "sql": """SELECT plant, warehouse,
       SUM(volume_tons) AS stock_tons,
       MIN(min_safety_stock_tons) AS safety_stock,
       CASE WHEN SUM(volume_tons) < MIN(min_safety_stock_tons)
            THEN 'НИЖЕ Safety Stock' ELSE 'Норма' END AS status
FROM inventory
WHERE date = (SELECT MAX(date) FROM inventory)
  AND material_type = 'coke'
GROUP BY plant, warehouse
HAVING stock_tons < safety_stock""",
    },
    {
        "question": "Хватит ли пека до следующей поставки?",
        "sql": """SELECT i.plant,
       SUM(i.volume_tons) AS current_stock,
       ROUND(AVG(pp.actual_pitch_consumed_tons) / 30, 1) AS daily_consumption,
       ROUND(SUM(i.volume_tons) / (AVG(pp.actual_pitch_consumed_tons) / 30), 1) AS days_of_stock
FROM inventory i
JOIN production_plan pp ON i.plant = pp.plant
WHERE i.date = (SELECT MAX(date) FROM inventory)
  AND i.material_type = 'pitch'
GROUP BY i.plant""",
    },
    # === Logistics ===
    {
        "question": "Какие поставки сейчас в пути?",
        "sql": """SELECT purchase_id, transporter, eta_date, deviation_days
FROM logistics
WHERE current_status = 'in_transit'
ORDER BY eta_date""",
    },
    {
        "question": "Сколько поставок задержано?",
        "sql": """SELECT COUNT(*) AS delayed_count,
       AVG(deviation_days) AS avg_delay_days
FROM logistics
WHERE current_status = 'delayed' OR deviation_days > 0""",
    },
    {
        "question": "Какие причины задержек?",
        "sql": """SELECT deviation_reason,
       COUNT(*) AS occurrences,
       ROUND(AVG(deviation_days), 1) AS avg_delay
FROM logistics
WHERE deviation_days > 0 AND deviation_reason != ''
GROUP BY deviation_reason ORDER BY occurrences DESC""",
    },
    {
        "question": "Когда следующая отгрузка от поставщика?",
        "sql": """SELECT p.supplier_name, l.eta_date, p.volume_tons, p.status
FROM logistics l
JOIN purchases p ON l.purchase_id = p.purchase_id
WHERE l.current_status IN ('in_transit', 'pending', 'shipped')
  AND p.status != 'delivered'
ORDER BY l.eta_date""",
    },
    # === Multi-plant ===
    {
        "question": "Сравни затраты на пек по заводам",
        "sql": """SELECT warehouse,
       SUM(volume_tons) AS total_volume,
       ROUND(AVG(price_per_ton), 0) AS avg_price,
       SUM(total_cost) AS total_cost
FROM purchases
WHERE status = 'delivered' AND currency = 'RUB'
GROUP BY warehouse ORDER BY total_cost DESC""",
    },
    {
        "question": "Сколько пека нужно каждому заводу на следующий квартал?",
        "sql": """SELECT plant,
       SUM(aluminum_output_tons) AS al_tons,
       ROUND(SUM(aluminum_output_tons) * 0.55 * 0.28, 0) AS pitch_demand,
       ROUND(SUM(aluminum_output_tons) * 0.55 * 0.72, 0) AS coke_demand
FROM production_plan
WHERE month >= DATE('now', 'start of month')
  AND month < DATE('now', 'start of month', '+3 months')
GROUP BY plant""",
    },
    # === Риски ===
    {
        "question": "Какая концентрация поставщиков?",
        "sql": """WITH shares AS (
    SELECT supplier_name,
           SUM(volume_tons) * 100.0 / SUM(SUM(volume_tons)) OVER() AS share_pct
    FROM purchases WHERE status = 'delivered'
    GROUP BY supplier_name
)
SELECT ROUND(SUM(share_pct * share_pct), 0) AS hhi,
       CASE WHEN SUM(share_pct * share_pct) < 1500 THEN 'Низкая'
            WHEN SUM(share_pct * share_pct) < 2500 THEN 'Средняя'
            ELSE 'Высокая' END AS level
FROM shares""",
    },
    # === Формулы ценообразования ===
    {
        "question": "Какие формулы ценообразования у нас есть?",
        "sql": """SELECT formula_id, contract_id, supplier_id, formula_type,
       base_price_value, currency, indexation_method, premium_or_discount,
       volume_discount_pct, logistics_cost_per_ton
FROM contract_pricing_formulas
WHERE is_active = 1
ORDER BY supplier_id""",
    },
    {
        "question": "Какая базовая цена по каждому поставщику?",
        "sql": """SELECT supplier_id, contract_id, formula_type,
       base_price_value, currency,
       COALESCE(indexation_method, 'нет') AS indexation,
       COALESCE(premium_or_discount, 0) AS premium_pct
FROM contract_pricing_formulas
WHERE is_active = 1
ORDER BY base_price_value DESC""",
    },
    {
        "question": "Какие контракты с плавающей формулой?",
        "sql": """SELECT formula_id, contract_id, supplier_id,
       base_price_value, currency, indexation_method, indexation_index,
       indexation_frequency
FROM contract_pricing_formulas
WHERE formula_type = 'floating' AND is_active = 1
ORDER BY supplier_id""",
    },
    {
        "question": "Сколько стоит доставка по поставщикам?",
        "sql": """SELECT supplier_id, contract_id, formula_type,
       logistics_cost_per_ton, logistics_included
FROM contract_pricing_formulas
WHERE is_active = 1
ORDER BY logistics_cost_per_ton DESC""",
    },
    {
        "question": "Какие скидки за объём действуют?",
        "sql": """SELECT supplier_id, contract_id, base_price_value, currency,
       volume_discount_threshold_tons, volume_discount_pct,
       ROUND(base_price_value * volume_discount_pct / 100, 2) AS discount_per_ton
FROM contract_pricing_formulas
WHERE volume_discount_pct > 0 AND is_active = 1
ORDER BY volume_discount_pct DESC""",
    },
    {
        "question": "Какие штрафы за просрочку?",
        "sql": """SELECT supplier_id, contract_id, base_price_value, currency,
       penalty_per_day_pct,
       ROUND(base_price_value * penalty_per_day_pct / 100, 2) AS penalty_per_day_rub
FROM contract_pricing_formulas
WHERE penalty_per_day_pct > 0 AND is_active = 1
ORDER BY penalty_per_day_pct DESC""",
    },
    {
        "question": "Сравни базовые цены поставщиков пека",
        "sql": """SELECT supplier_id,
       base_price_value AS base_price,
       currency,
       formula_type,
       COALESCE(premium_or_discount, 0) AS premium_pct,
       COALESCE(volume_discount_pct, 0) AS volume_discount_pct
FROM contract_pricing_formulas
WHERE is_active = 1
ORDER BY CASE WHEN currency = 'RUB' THEN base_price_value ELSE base_price_value * (SELECT rate FROM exchange_rates WHERE currency='USD' ORDER BY date DESC LIMIT 1) END DESC""",
    },
    {
        "question": "Какая формула у поставщика SUP-003?",
        "sql": """SELECT formula_id, contract_id, supplier_id, formula_type,
       base_price_value, currency, indexation_method, indexation_index,
       indexation_frequency, premium_or_discount, volume_discount_threshold_tons,
       volume_discount_pct, penalty_per_day_pct, logistics_included,
       logistics_cost_per_ton, valid_from, valid_to, notes
FROM contract_pricing_formulas
WHERE supplier_id = 'SUP-003' AND is_active = 1""",
    },
    {
        "question": "Покажи динамику средней цены закупок по месяцам",
        "sql": """SELECT strftime('%Y-%m', date) AS month,
       ROUND(AVG(price_per_ton), 0) AS avg_price,
       SUM(volume_tons) AS total_volume
FROM purchases
WHERE status = 'delivered' AND currency = 'RUB'
GROUP BY month ORDER BY month""",
    },
    {
        "question": "Как менялись рыночные цены на пек?",
        "sql": """SELECT strftime('%Y-%m', date) AS month,
       ROUND(AVG(price_rub_per_ton), 0) AS market_price,
       ROUND(AVG(price_usd_per_mt), 2) AS market_price_usd
FROM market_prices
WHERE region = 'Россия'
GROUP BY month ORDER BY month""",
    },
    {
        "question": "Сравни наши закупки с рыночными ценами по месяцам",
        "sql": """SELECT strftime('%Y-%m', p.date) AS month,
       ROUND(AVG(p.price_per_ton), 0) AS our_price,
       ROUND(AVG(mp.price_rub_per_ton), 0) AS market_price,
       ROUND(AVG(p.price_per_ton) - AVG(mp.price_rub_per_ton), 0) AS diff_rub
FROM purchases p
LEFT JOIN market_prices mp ON strftime('%Y-%m', p.date) = strftime('%Y-%m', mp.date) AND mp.region = 'Россия'
WHERE p.status = 'delivered' AND p.currency = 'RUB'
GROUP BY month ORDER BY month""",
    },
    {
        "question": "Посчитай экспортный паритет для поставщика",
        "sql": """SELECT
    p.supplier_name,
    ROUND(AVG(p.price_per_ton), 2) AS domestic_price,
    COUNT(*) AS deliveries
FROM purchases p
WHERE p.status = 'delivered'
GROUP BY p.supplier_name
ORDER BY domestic_price""",
    },
    {
        "question": "Посчитай нетбэки по поставщикам",
        "sql": """SELECT
    p.supplier_name,
    ROUND(AVG(p.price_per_ton), 2) AS purchase_price,
    ROUND(AVG(mp.price_usd_per_mt) * (SELECT rate FROM exchange_rates WHERE currency='USD' ORDER BY date DESC LIMIT 1), 2) AS selling_price_rub,
    ROUND(AVG(mp.price_usd_per_mt) * (SELECT rate FROM exchange_rates WHERE currency='USD' ORDER BY date DESC LIMIT 1) - AVG(p.price_per_ton), 2) AS netback,
    COUNT(*) AS deliveries
FROM purchases p
JOIN market_prices mp ON strftime('%Y-%m', p.date) = strftime('%Y-%m', mp.date)
WHERE p.status = 'delivered' AND mp.region = 'Китай'
GROUP BY p.supplier_name
ORDER BY netback DESC""",
    },
    # === Бокситы ===
    {
        "question": "Сколько бокситов мы закупили за последний квартал?",
        "sql": """SELECT SUM(volume_tons) AS total_volume_tons,
       COUNT(*) AS total_purchases,
       ROUND(AVG(price_per_ton), 0) AS avg_price
FROM bauxite
WHERE delivery_date BETWEEN DATE('now', '-3 months') AND DATE('now')
  AND status = 'delivered'""",
    },
    {
        "question": "Какой боксит лучший по содержанию Al2O3?",
        "sql": """SELECT bauxite_id, supplier_name, delivery_date,
       al2o3_content_pct, fe2o3_content_pct, sio2_content_pct, volume_tons
FROM bauxite
WHERE status = 'delivered'
ORDER BY al2o3_content_pct DESC LIMIT 5""",
    },
    # === Глинозём ===
    {
        "question": "Какой глинозём с лучшим содержанием Al2O3?",
        "sql": """SELECT alumina_id, supplier_name, delivery_date,
       al2o3_content_pct, na2o_content_pct, volume_tons
FROM alumina
WHERE status = 'delivered'
ORDER BY al2o3_content_pct DESC LIMIT 5""",
    },
    {
        "question": "Сравни цены на глинозём по поставщикам",
        "sql": """SELECT supplier_name,
       ROUND(AVG(price_per_ton), 0) AS avg_price,
       SUM(volume_tons) AS total_volume,
       COUNT(*) AS deliveries
FROM alumina
WHERE status = 'delivered'
GROUP BY supplier_name ORDER BY avg_price""",
    },
    # === Энергия ===
    {
        "question": "Сколько электроэнергии потребляет каждый завод?",
        "sql": """SELECT plant,
       SUM(electricity_mwh) AS total_mwh,
       SUM(natural_gas_mcm) AS total_gas_mcm,
       ROUND(SUM(electricity_mwh) / SUM(aluminum_output_tons), 1) AS mwh_per_ton_al
FROM energy_consumption
GROUP BY plant ORDER BY total_mwh DESC""",
    },
    {
        "question": "Какая энергоёмкость по заводам?",
        "sql": """SELECT plant, month,
       ROUND(SUM(electricity_mwh) / SUM(aluminum_output_tons), 1) AS energy_intensity_mwh_per_ton
FROM energy_consumption
WHERE month >= DATE('now', '-12 months')
GROUP BY plant, month ORDER BY plant, month""",
    },
    {
        "question": "Часы пик и внерабочие по электроэнергии?",
        "sql": """SELECT plant,
       SUM(CASE WHEN is_peak = 1 THEN electricity_mwh ELSE 0 END) AS peak_mwh,
       SUM(CASE WHEN is_peak = 0 THEN electricity_mwh ELSE 0 END) AS offpeak_mwh,
       ROUND(SUM(CASE WHEN is_peak = 1 THEN electricity_mwh ELSE 0 END) * 100.0 / SUM(electricity_mwh), 1) AS peak_pct
FROM energy_consumption
GROUP BY plant ORDER BY peak_pct DESC""",
    },
    # === Уголь ===
    {
        "question": "Какой уголь с лучшей теплотой сгорания?",
        "sql": """SELECT coal_id, supplier_name, delivery_date,
       calorific_value_mj_kg, ash_content_pct, sulfur_pct, volume_tons
FROM coal
WHERE status = 'delivered'
ORDER BY calorific_value_mj_kg DESC LIMIT 5""",
    },
    {
        "question": "Обзор закупок угля",
        "sql": """SELECT supplier_name,
       SUM(volume_tons) AS total_volume,
       ROUND(AVG(calorific_value_mj_kg), 1) AS avg_calorific,
       ROUND(AVG(price_per_ton), 0) AS avg_price,
       COUNT(*) AS deliveries
FROM coal
WHERE status = 'delivered'
GROUP BY supplier_name ORDER BY total_volume DESC""",
    },
    # === Газ ===
    {
        "question": "Какие тарифы на газ по контрактам?",
        "sql": """SELECT gas_id, supplier_name, delivery_date,
       price_per_tcm, volume_tcm, contract_reference
FROM gas
WHERE status = 'delivered'
ORDER BY price_per_tcm""",
    },
    # === NaOH ===
    {
        "question": "Какой самый дешёвый едкий натр?",
        "sql": """SELECT naoh_id, supplier_name, delivery_date,
       naoh_content_pct, naoh_purity_pct, price_per_ton, volume_tons
FROM naoh
WHERE status = 'delivered'
ORDER BY price_per_ton LIMIT 5""",
    },
    # === Криолит ===
    {
        "question": "Криолит по поставщикам",
        "sql": """SELECT supplier_name,
       COUNT(*) AS deliveries,
       SUM(volume_tons) AS total_volume,
       ROUND(AVG(price_per_ton), 0) AS avg_price,
       ROUND(AVG(cri_ratio), 2) AS avg_cri
FROM cryolite
WHERE status = 'delivered'
GROUP BY supplier_name ORDER BY total_volume DESC""",
    },
    # === Аноды ===
    {
        "question": "Производство анодов по месяцам",
        "sql": """SELECT month,
       SUM(anodes_produced) AS total_anodes,
       SUM(anode_scrap_pct) AS avg_scrap_pct,
       ROUND(SUM(consumed_tons) / SUM(anodes_produced), 2) AS tons_per_anode
FROM anode_production
GROUP BY month ORDER BY month""",
    },
    # === Проволока ===
    {
        "question": "Проволока по элементам и поставщикам",
        "sql": """SELECT element, supplier_name,
       COUNT(*) AS deliveries,
       SUM(volume_tons) AS total_volume,
       ROUND(AVG(price_per_ton), 0) AS avg_price
FROM ligature
WHERE status = 'delivered'
GROUP BY element, supplier_name ORDER BY element, total_volume DESC""",
    },
    # === Огнеупоры ===
    {
        "question": "Огнеупоры по сроку службы",
        "sql": """SELECT brick_type, refractory_type,
       COUNT(*) AS total,
       ROUND(AVG(service_life_days), 0) AS avg_life_days,
       ROUND(AVG(replacement_cost_per_ton), 0) AS avg_cost
FROM refractory_materials
GROUP BY brick_type, refractory_type ORDER BY avg_life_days DESC""",
    },
    # === Сезонность ===
    {
        "question": "Сезонный паттерн цен на пек",
        "sql": """SELECT CAST(strftime('%m', date) AS INTEGER) AS month_num,
       COUNT(*) AS purchases,
       ROUND(AVG(price_per_ton), 0) AS avg_price,
       MIN(price_per_ton) AS min_price,
       MAX(price_per_ton) AS max_price
FROM purchases
WHERE status = 'delivered' AND currency = 'RUB'
GROUP BY month_num ORDER BY month_num""",
    },
    # === Структура затрат ===
    {
        "question": "Структура стоимости: пек + кокс + энергия",
        "sql": """SELECT 'Пек' AS component,
       SUM(total_cost) AS total_cost_rub,
       ROUND(SUM(total_cost) * 100.0 / (SELECT SUM(total_cost) FROM purchases WHERE status='delivered'), 1) AS pct
FROM purchases WHERE status = 'delivered'
UNION ALL
SELECT 'Кокс',
       SUM(volume_tons * price_per_ton),
       ROUND(SUM(volume_tons * price_per_ton) * 100.0 / (SELECT SUM(total_cost) FROM purchases WHERE status='delivered'), 1)
FROM petroleum_coke WHERE status = 'delivered'""",
    },
]


def extract_sql(response_text: str) -> str | None:
    """Извлечь SQL из ответа LLM."""
    match = re.search(r"```sql\s*\n(.*?)\n```", response_text, re.DOTALL)
    if match:
        return match.group(1).strip()
    match = re.search(r"(SELECT\s+.+)", response_text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return None


NAVIGATION_LABELS = {
    "/": "Дашборд",
    "/chat": "Чат AI",
    "/inventory": "Склад",
    "/logistics": "Логистика",
    "/pricing": "Цены",
    "/budget": "Бюджет",
    "/digest": "Дайджест",
    "/world": "Карта мира",
}


def extract_navigation(response_text: str) -> list[dict]:
    """Извлечь навигационные маркеры [NAVIGATE:/path] из ответа LLM."""
    matches = re.findall(r"\[NAVIGATE:(/[^\]]*)\]", response_text)
    seen = set()
    result = []
    for path in matches:
        path = path.rstrip("/")
        if not path:
            path = "/"
        if path not in seen:
            seen.add(path)
            result.append({"path": path, "label": NAVIGATION_LABELS.get(path, path)})
    return result


def strip_navigation(response_text: str) -> str:
    """Убрать навигационные маркеры из текста ответа."""
    return re.sub(r"\s*\[NAVIGATE:[^\]]*\]", "", response_text).strip()


def validate_sql(sql: str) -> tuple[bool, str]:
    """Базовая валидация SQL. Разрешает SELECT и CTE (WITH ... AS ... SELECT)."""
    sql_upper = sql.upper().strip()
    is_select = sql_upper.startswith("SELECT")
    is_cte = sql_upper.startswith("WITH") and "SELECT" in sql_upper
    if not is_select and not is_cte:
        return False, "Разрешены только SELECT-запросы (и CTE)"
    m = _FORBIDDEN_SQL.search(sql)
    if m:
        return False, f"Операция {m.group(1).upper()} запрещена"
    return True, "OK"


def build_messages(question: str, schema: str, knowledge: str | None = None) -> list[dict]:
    """Собрать messages для LLM API с few-shot примерами."""
    if knowledge is None:
        knowledge = load_knowledge()
    messages = [{"role": "system", "content": SYSTEM_PROMPT + "\n\n" + knowledge + "\n\n" + schema}]

    for ex in FEW_SHOT_EXAMPLES[:52]:
        messages.append({"role": "user", "content": ex["question"]})
        messages.append({"role": "assistant", "content": f"```sql\n{ex['sql'].strip()}\n```"})

    messages.append({"role": "user", "content": question})
    return messages


def generate_answer(question: str, model: str = "gpt-4o") -> dict:
    """Полный цикл: вопрос → SQL → выполнение → ответ."""
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key:
        return _demo_answer(question)

    client = _get_client()
    schema = get_schema_description()
    knowledge = load_knowledge()

    messages = build_messages(question, schema, knowledge)

    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.1,
            max_tokens=2000,
        )
        reply = response.choices[0].message.content
    except Exception as e:
        return {"sql": None, "answer": "", "data": None, "error": f"Ошибка API: {e}", "navigation": []}

    navigation = extract_navigation(reply)
    reply_clean = strip_navigation(reply)

    sql = extract_sql(reply)
    if sql is None:
        return {"sql": None, "answer": reply_clean, "data": None, "error": None, "navigation": navigation}

    valid, msg = validate_sql(sql)
    if not valid:
        return {"sql": sql, "answer": reply_clean, "data": None, "error": msg, "navigation": navigation}

    df = run_query(sql)
    if df is None:
        return {"sql": sql, "answer": reply_clean, "data": None, "error": "Ошибка выполнения SQL", "navigation": navigation}

    data = df.to_dict(orient="records")
    return {"sql": sql, "answer": reply_clean, "data": data, "error": None, "navigation": navigation}
