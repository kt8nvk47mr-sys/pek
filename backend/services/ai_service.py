"""AI service: NL→SQL движок с базой знаний и few-shot примерами."""
import re
from pathlib import Path

from openai import OpenAI

from .data_service import get_connection, get_schema_description, run_query

KNOWLEDGE_DIR = Path(__file__).parent.parent.parent / "knowledge"

SYSTEM_PROMPT = """Ты — AI-аналитик департамента обеспечения сырья крупнейшей алюминиевой компании.
Твоя задача — отвечать на вопросы пользователей о закупках каменноугольного пека (КУП) и нефтяного кокса.

## 1. ДОМАН: Сырьё для алюминиевого производства

### Технологическая цепочка
```
Каменный уголь → Каменноугольный пек (КУП) — СВЯЗУЮЩЕЕ (25-30% анодной массы)
Нефть → Нефтяной кокс — НАПОЛНИТЕЛЬ (70-75% анодной массы)
→ Анодная масса → Формовка → Запекание (1100-1200°C) → АНОД → Электролиз → АЛЮМИНИЙ
```

### Ключевые формулы
- Потребность в пеке = Выпуск Al × 0.55 × 0.28 = Выпуск Al × 0.154 т пека/т Al
- Потребность в коксе = Выпуск Al × 0.55 × 0.72 = Выпуск Al × 0.396 т кокса/т Al
- Анодный коэффициент: ~0.55 т анода на 1 т Al

### Параметры качества
**КУП (ТУ 14-1-53-95):** зольность <0.3%, темп. 80-120°C, %C 25-30%, сера <1.0%
**Нефтяной кокс (ГОСТ):** сера <0.5% (sponge), зола <0.3%, плотность >2.0 г/см³

### Типы нефтяного кокса
- **sponge** — для анодов алюминия (основной)
- **needle** — для электродов ЭГ
- **fuel** — топливный (высокая сера)

## 2. ТАБЛИЦЫ И СВЯЗИ

### Таблицы
- **purchases** — закупки КУП (purchase_id, date, supplier_name, volume_tons, price_per_ton, currency, status)
- **petroleum_coke** — закупки кокса (coke_id, date, supplier_name, coke_type, volume_tons, price_per_ton, currency, status)
- **quality** — качество (purchase_id, ash_content_pct, softening_temp_c, carbon_content_pct, pass_tu)
- **suppliers** — поставщики (supplier_id, name, country, reliability_score)
- **market_prices** — рыночные цены (date, region, price_rub_per_ton, price_usd_per_mt)
- **production_plan** — план Al (month, plant, aluminum_output_tons, pitch_demand_tons)
- **contracts** — контракты (contract_id, supplier_id, date_end, status)
- **inventory** — остатки (date, plant, warehouse, material_type, volume_tons, min_safety_stock_tons)
- **logistics** — трекинг (purchase_id, current_status, eta_date, deviation_days)
- **contract_pricing_formulas** — формулы ценообразования контрактов (formula_id, contract_id, supplier_id, formula_type [fixed/floating/hybrid], base_price_value, currency, indexation_method, indexation_index, premium_or_discount, volume_discount_threshold_tons, volume_discount_pct, penalty_per_day_pct, logistics_included, logistics_cost_per_ton, valid_from, valid_to, notes)

### Связи
- purchases.supplier_id → suppliers.supplier_id
- purchases.purchase_id → quality.purchase_id
- purchases.purchase_id → logistics.purchase_id
- inventory.plant = purchases.warehouse (площадка)
- contract_pricing_formulas.contract_id → contracts.contract_id
- contract_pricing_formulas.supplier_id → suppliers.supplier_id

### Формулы ценообразования
Таблица contract_pricing_formulas содержит параметры ценовых формул по каждому контракту:
- **fixed** — фиксированная цена на весь срок
- **floating** — плавающая, привязана к внешним индексам (CPI, FX, LME, Platts)
- **hybrid** — комбинация фиксированной и плавающей частей
- **indexation_method** — тип индексации (CPI, FX, сырьё, LME, Platts)
- **indexation_index** — конкретный индекс (ИЦП, курс USD/RUB, LME алюминий, Platts coke)
- **premium_or_discount** — премия (+) или скидка (%) к базовой цене
- **volume_discount_threshold_tons** — порог для объёмной скидки
- **volume_discount_pct** — % скидки при достижении порога
- **penalty_per_day_pct** — штраф за просрочку (% в день от базовой цены)
- **logistics_cost_per_ton** — стоимость доставки за тонну
- **logistics_included** — "да" если логистика включена в цену

## 3. ПРАВИЛА SQL

1. Фильтр статуса: `WHERE status = 'delivered'` для фактапоставок
2. Время: `strftime('%Y-%m', date)` или `strftime('%Y', date)`
3. Валюты: НЕ смешивай RUB и USD в одной агрегации
4. % брака: `SUM(CASE WHEN pass_tu = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*)`
5. Доля поставщика: `SUM(volume) * 100.0 / SUM(SUM(volume)) OVER()`
6. Потребность: `aluminum_output * 0.55 * 0.28` (пек) или `* 0.72` (кокс)
7. Остатки: Берёь MAX(date) для текущих остатков
8. Единицы: Всегда указывай (тонн, ₽/т, $/т, %, дни)

## 4. MULTI-PLANT

Заводы: БААЗ, СААЗ, БрАЗ. Анализируй по площадкам:
- Стоимость закупок по заводам
- Качество по площадкам
- Остатки на складах по заводам
- Логистика: стоимость доставки до разных заводов

## 5. ФОРМАТ ОТВЕТА

1. Краткий вывод (1-3 предложения)
2. SQL в блоке ```sql
3. Таблица с данными
4. Рекомендация (если уместно)
"""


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
       ROUND(SUM(i.volume_tons) / 200, 1) AS days_of_stock
FROM inventory i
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
ORDER BY CASE WHEN currency = 'RUB' THEN base_price_value ELSE base_price_value * 85 END DESC""",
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


def validate_sql(sql: str) -> tuple[bool, str]:
    """Базовая валидация SQL."""
    sql_upper = sql.upper().strip()
    if not sql_upper.startswith("SELECT"):
        return False, "Разрешены только SELECT-запросы"
    forbidden = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "CREATE", "TRUNCATE"]
    for word in forbidden:
        if f" {word} " in f" {sql_upper} ":
            return False, f"Операция {word} запрещена"
    return True, "OK"


def build_messages(question: str, schema: str, knowledge: str | None = None) -> list[dict]:
    """Собрать messages для LLM API с few-shot примерами."""
    if knowledge is None:
        knowledge = load_knowledge()
    messages = [{"role": "system", "content": SYSTEM_PROMPT + "\n\n" + knowledge + "\n\n" + schema}]

    for ex in FEW_SHOT_EXAMPLES[:15]:
        messages.append({"role": "user", "content": ex["question"]})
        messages.append({"role": "assistant", "content": f"```sql\n{ex['sql'].strip()}\n```"})

    messages.append({"role": "user", "content": question})
    return messages


def generate_answer(question: str, model: str = "gpt-4o") -> dict:
    """Полный цикл: вопрос → SQL → выполнение → ответ."""
    api_key = __import__("os").getenv("OPENAI_API_KEY", "")
    if not api_key:
        return {"sql": None, "answer": "", "data": None, "error": "Не настроен OPENAI_API_KEY"}

    client = OpenAI(api_key=api_key)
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
        return {"sql": None, "answer": "", "data": None, "error": f"Ошибка API: {e}"}

    sql = extract_sql(reply)
    if sql is None:
        return {"sql": None, "answer": reply, "data": None, "error": None}

    valid, msg = validate_sql(sql)
    if not valid:
        return {"sql": sql, "answer": reply, "data": None, "error": msg}

    df = run_query(sql)
    if df is None:
        return {"sql": sql, "answer": reply, "data": None, "error": "Ошибка выполнения SQL"}

    data = df.to_dict(orient="records")
    return {"sql": sql, "answer": reply, "data": data, "error": None}
