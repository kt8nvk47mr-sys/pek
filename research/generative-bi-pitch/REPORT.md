# Generative BI MVP: Закупка каменноугольного пека для алюминиевого производства

> Generated 2026-07-14 · depth: standard · 53 sources · workspace: research/generative-bi-pitch/

## Executive summary

- **Каменноугольный пек (КУП)** — критичное связующее для анодов в алюминиевой плавке. Мировой рынок ~$4.76 млрд (2026), CAGR 4.45%. 52.54% потребления — алюминиевое производство [4][5].
- **Generative BI** — парадигма, заменяющая статические дашборды разговорным интерфейсом через LLM. На 2026 год: 3% организаций в полной эксплуатации, >50% в пилотах [11]. GenBI становится intelligence layer над traditional BI [12].
- **MVP за 2 недели технически реализуем**: стек Streamlit + Vanna AI (text-to-SQL) + LLM API позволяет подключиться к DWH через SQLAlchemy без построения витрин данных [3][4].
- **Данные**: прямого публичного API для российского рынка КУП нет. Для MVP — выгрузки из ERP (1С/SAP) в CSV + Intratec API ($348/год) для рыночных котировок [1][8].
- **Кейсы отрасли**: C3 AI в стали — $50M+ value, 97% accuracy NL-запросов [1][2]; Tata Steel — $1.4B savings через AI [4]. Procurement AI в mining даёт 3-6% sourcing savings [6].
- **Ключевой риск**: за 2 недели не получится построить production-ready семантический слой. MVP будет работать с raw-данными, точность NL-запросов зависит от качества промпта и schema-описания.

## Background & scope

Владелец крупнейшей алюминиевой компании страны поручил создать MVP generative BI приложения для задачи закупки и поставки каменноугольного пека. Дедлайн — 2 недели. Существует DWH, но настраивать витрины данных и инфраструктуру не успеем. Задача: показать ценность GenBI на конкретном кейсе procurement.

## 1. Домен: Каменноугольный пек в алюминиевом производстве

### 1.1 Что такое КУП и зачем он нужен

Каменноугольный пек — побочный продукт коксования каменного угля (выход ~3% от массы угля) [12]. Используется как **связующее** для углеродных электродов: кокс + пек → аноды → электролиз алюминия [1][5].

Два типа анодов:
- **Пропечённые (prebaked)** — запекаются при 1100-1200°C, 300-400 часов [6]
- **Зёдерберг** — непрерывная электродная масса

### 1.2 Ключевые параметры качества (для аналитики закупок)

| Параметр | Значение | Источник |
|---|---|---|
| Плотность пека | 1.2-1.3 г/см³ | [2] |
| Свободный углерод | 8-30% (зависит от temp. размягчения) | [3] |
| Зольность | ≥0.2% | [3] |
| Сопротивление анода | 50-60 мкОм·м | [7] |
| ПАУ-содержание | высокое (канцерогенность) | [9] |

### 1.3 Масштаб потребления

Типичная плавильня: 300-720 ванн, ~1 тонна алюминия/сутки на ванну [8]. На 1 тонну алюминия требуется ~0.5-0.6 тонны анодной массы, из которых 25-30% — пек. **Одна крупная плавильня потребляет 50,000-100,000 тонн пека в год.**

### 1.4 Рынок

- Глобальный рынок КУП: **$4.76 млрд** (2026), CAGR 4.45% [4]
- Алюминиевое производство: **52.54%** потребления [4]
- Азиатско-тихоокеанский регион: **63.61%** рынка [4]
- Ключевые поставщики: Rain Carbon, Himadri, Koppers, Deza, JFE Chemical [5]
- Текущие цены (Intratec, 2025): США CIF $1000/mt, Китай EXW $420/mt, Европа FOB $710/mt [8]

## 2. Generative BI: концепция и архитектура

### 2.1 Определение

GenBI — парадигма, интегрирующая LLM/NLP для разговорного взаимодействия с данными. Пользователь задаёт вопрос на естественном языке → LLM генерирует SQL/код → возвращает ответ с графиками [1][12].

**Ключевое отличие от traditional BI**: произвольные NL-запросы вместо предопределённых дашбордов. Ответ за секунды вместо дней [2][3].

### 2.2 Три проблемы traditional BI, которые решает GenBI

1. **Dashboard Bottleneck** — каждый новый вопрос требует новый дашборд (2-5 дней) [3]
2. **Interpretation Gap** — график не объясняет "почему" [3]
3. **Maintenance Overhead** — организации недооценивают стоимость на 50%+ [3]

### 2.3 Архитектура GenBI

```
┌─────────────────────────────────────────────┐
│           Пользователь (NL-вопрос)           │
└─────────────────┬───────────────────────────┘
                  ▼
┌─────────────────────────────────────────────┐
│         LLM Layer (GPT-4 / Claude /         │
│         локальная модель / SQLCoder)         │
│  • NL → SQL conversion                      │
│  • Контекст: schema, бизнес-логика          │
└─────────────────┬───────────────────────────┘
                  ▼
┌─────────────────────────────────────────────┐
│         Semantic Layer (опционально)         │
│  • LookML / dbt metrics / Cube.js           │
│  • Бизнес-определения метрик               │
│  • Контроль доступа                         │
└─────────────────┬───────────────────────────┘
                  ▼
┌─────────────────────────────────────────────┐
│         Data Connectors (SQLAlchemy)         │
│  • DWH (PostgreSQL, MS SQL, etc.)           │
│  • CSV/Excel файлы                          │
│  • Внешние API (Intratec, Argus)            │
└─────────────────────────────────────────────┘
```

### 2.4 Рыночные решения

| Решение | Тип | Ключевая особенность | Источник |
|---|---|---|---|
| ThoughtSpot Sage | Коммерческий | BYOM (GPT-4, приватный GPT), Agentic Analytics | [7][8] |
| Google Looker + Gemini | Коммерческий | Семантический слой, снижение ошибок на 2/3 | [6] |
| Microsoft Copilot in Power BI | Коммерческий | Интеграция с Azure, M365 | [5] |
| **Vanna AI** | Open-source | 23.8k stars, text-to-SQL, встроенный chat UI | F3 |
| **SQLCoder** | Open-source | 96% accuracy vs GPT-4 72% на date-запросах | F3 |

### 2.5 Статус рынка GenBI (2026)

- **3%** организаций в полной эксплуатации [11]
- **>50%** в стадии пилота [11]
- **60-70%** снижение 3-летнего TCO vs traditional BI [4]
- **80%** procurement executives считают AI ключевым трендом на 5 лет (Hackett Group) [7]

## 3. Техническая реализуемость MVP за 2 недели

### 3.1 Стек для MVP

```
Frontend:  Streamlit (chat UI, <50 строк Python)
Backend:   Vanna AI (text-to-SQL) или LangChain SQL Agent
LLM:       GPT-4o / Claude / SQLCoder-70b
Data:      SQLAlchemy → DWH (или CSV/Parquet для демо)
Charts:    Plotly (встроен в Vanna/Streamlit)
Deploy:    Streamlit Cloud / внутренний сервер
```

### 3.2 Почему это работает за 2 недели

1. **Vanna AI** — готовый фреймворк: `pip install vanna`, подключаем к БД, получаем chat UI с streaming и графиками [3][4]
2. **Streamlit** — нативная интеграция с 17+ типами БД без промежуточного слоя [2]
3. **SQLCoder** — специализированный LLM для text-to-SQL, превосходит GPT-4 в SQL-задачах [5]
4. **Semantic layer MVP** — достаточно описания schema в промпте LLM (без LookML/dbt)

### 3.3 Обход ограничения DWH

**Вариант A (предпочтительный):** Подключение к DWH через SQLAlchemy напрямую + кеширование запросов (ttl=10m) [8]. Без построения витрин — LLM работает с raw-схемой.

**Вариант B (если DWH недоступен):** Ручные выгрузки из ERP → CSV/Excel → подключение через pandas/SQLite. Для демо — sufficient.

**Вариант C (гибрид):** Основные данные из DWH + рыночные котировки из Intratec API ($348/год) [1][2].

### 3.4 Timeline (2 недели)

| День | Задача | Результат |
|---|---|---|
| 1-2 | Сбор данных, описание схемы DWH | Data dictionary, sample datasets |
| 3-4 | Настройка Vanna AI + подключение к БД | Рабочий text-to-SQL |
| 5-6 | Промпт-инжиниринг для домена КУП | Точность NL-запросов >85% |
| 7-8 | UI: дашборды, графики, compare-вид | Streamlit app с визуализацией |
| 9-10 | Интеграция рыночных данных (Intratec) | Дашборд "Рынок vs Наши закупки" |
| 11-12 | Тестирование, багфиксы, edge cases | Стабильная версия |
| 13-14 | Демо-сценарии, презентация для owner | Готовый MVP |

## 4. Источники данных для аналитики закупок КУП

### 4.1 Внутренние данные (из DWH/ERP)

| Данные | Источник | Приоритет |
|---|---|---|
| История закупок (объёмы, цены, поставщики) | ERP (1С/SAP) | Критично |
| Качество поставок (соответствие ТУ) | Лаборатория / QC | Высокий |
| Логистика (срока поставки, транспорт) | ERP / TMS | Средний |
| Потребность в пеке (план производства) | MRP/ERP | Высокий |
| Контракты и условия | ERP / Legal | Средний |

### 4.2 Внешние данные

| Источник | Данные | Стоимость | Источник |
|---|---|---|---|
| **Intratec** | Котировки КУП по регионам | $348/год | [1][2] |
| **Argus Media** | Coal price index | по запросу | [9] |
| **Kpler** | Торговые потоки, отслеживание грузов | по запросу | [10] |
| **Mordor Intelligence** | Рыночные отчёты | $4,760+ | [4] |

### 4.3 Данные для MVP (без внешних подписок)

- Ручные выгрузки из ERP → CSV
- Публичные данные: курс валют, индекс транспортных тарифов
- Ручной ввод рыночных котировок (для демо)

## 5. Кейсы и аналоги в отрасли

### 5.1 Стальная промышленность

| Компания | Решение | Результат | Источник |
|---|---|---|---|
| Крупная стальная ($35B) | C3 AI (value chain) | $50M+ value, 98% снижение времени планирования | F5[1] |
| Крупная стальная | C3 Generative AI | 97% accuracy NL-запросов, >40% ускорение | F5[2] |
| Tata Steel | 260+ AI-алгоритмов | $1.4B savings, 90%+ first-time success | F5[4] |

### 5.2 Горнодобывающая промышленность

| Компания | Решение | Результат | Источник |
|---|---|---|---|
| Fortune 500 mining | C3 AI Reliability | $40M+ savings, предиктивное обслуживание | F5[3] |
| Крупная mining | BCG AI supply chain | Rail/port/execution scheduling | F5[5] |

### 5.3 Procurement AI в Mining & Metals

- Типичные savings: **3-6%** на addressed categories [F5[6]]
- Pentair: 90%+ spend classification accuracy, **$15M** working capital за 2 месяца [F5[8]]
- McKinsey: AI supply-chain revolution — demand forecasting, integrated business planning, dynamic optimization [F5[9]]

### 5.4 Gap: нет публичного кейса GenBI именно для алюминия/КУП

Это **преимущество** для MVP — компания будет пионером в нише.

## 6. Архитектура MVP

### 6.1 Системная архитектура

```
┌──────────────────────────────────────────────────────────────┐
│                    Streamlit Frontend                         │
│  ┌──────────┐  ┌──────────────┐  ┌────────────────────┐     │
│  │ Chat UI  │  │  Dashboards  │  │  Market Compare    │     │
│  │ (Vanna)  │  │  (Plotly)    │  │  (Intratec + ERP)  │     │
│  └────┬─────┘  └──────┬───────┘  └────────┬───────────┘     │
│       └───────────────┼───────────────────┘                 │
└───────────────────────┼──────────────────────────────────────┘
                        ▼
┌──────────────────────────────────────────────────────────────┐
│                  Vanna AI Engine                              │
│  • Text-to-SQL (LLM: GPT-4o / SQLCoder)                     │
│  • Schema context: data dictionary КУП                       │
│  • Training: примеры NL→SQL для домена                       │
└───────────────────────┬──────────────────────────────────────┘
                        ▼
┌──────────────────────────────────────────────────────────────┐
│               Data Layer (SQLAlchemy)                         │
│  ┌────────────┐  ┌──────────┐  ┌────────────────┐          │
│  │ DWH (raw)  │  │ CSV/File │  │ Intratec API   │          │
│  │ PostgreSQL │  │ cache    │  │ (цены КУП)     │          │
│  └────────────┘  └──────────┘  └────────────────┘          │
└──────────────────────────────────────────────────────────────┘
```

### 6.2 Ключевые сценарии использования

**Сценарий 1: "Какая средняя цена КУП за последние 3 месяца у поставщика X?"**
→ LLM → SQL → агрегация из DWH → ответ + тренд

**Сценарий 2: "Сравни наши закупки с рыночными котировками Intratec"**
→ LLM → SQL (наши данные) + API (рынок) → compare-таблица

**Сценарий 3: "Какие поставщики чаще всего нарушают ТУ по зольности?"**
→ LLM → SQL (join закупки + QC) → рейтинг + детали

**Сценарий 4: "Прогноз потребности в пеке на Q4 с учётом плана производства"**
→ LLM → SQL (MRP данные) → прогноз + график

**Сценарий 5: "Сгенерируй отчёт для тендера на поставку пека"**
→ LLM → шаблон + данные → DOCX/PDF отчёт

### 6.3 Промпт-инжиниринг для домена КУП

Ключевой элемент MVP — качественное описание схемы и бизнес-контекста в системном промпте:

```python
SYSTEM_PROMPT = """
Ты аналитик закупок каменноугольного пека (КУП) в алюминиевой компании.

Доступные таблицы:
- purchases: id, date, supplier, volume_tons, price_per_ton, currency, 
  delivery_date, contract_id
- quality: purchase_id, softening_temp, ash_content_pct, carbon_content_pct,
  quinoline_insolubles_pct, toluene_insolubles_pct, density
- suppliers: id, name, country, reliability_score, payment_terms
- market_prices: date, region, price_usd_per_mt, source
- production_plan: month, aluminum_output_tons, anode_consumption_factor

Бизнес-правила:
- Пек = 25-30% анодной массы
- Анодный коэффициент ≈ 0.5-0.6 т анода/т алюминия
- Ключевые ТУ: зольность <0.3%, температура размягчения 80-120°C
- Валюты: RUB, USD, CNY
"""
```

## 7. Риски и митигация

| Риск | Вероятность | Влияние | Митигация |
|---|---|---|---|
| DWH недоступен / нет доступа | Высокая | Критичное | Fallback на CSV-выгрузки |
| Неточность text-to-SQL (>15% ошибок) | Средняя | Высокое | Training examples, SQLCoder вместо GPT-4 |
| Нет рыночных данных для КУП в РФ | Высокая | Среднее | Intratec + ручной ввод котировок |
| Сопротивление пользователей | Низкая | Среднее | Demo-first подход, быстрые wins |
| Безопасность (PII, коммерческая тайна) | Средняя | Высокое | Row-level security, аудит запросов |
| Лимиты LLM API (rate, cost) | Низкая | Низкое | Кеширование, локальные модели |

## 8. Сравнение подходов к реализации

| Подход | Время | Стоимость | Качество NL | Поддержка |
|---|---|---|---|---|
| **Vanna AI + Streamlit** (Recommended) | 10-12 дней | Низкая (API costs) | Хорошее | Open-source,社区活跃 |
| LangChain SQL Agent + Streamlit | 12-14 дней | Низкая | Хорошее | Open-source |
| ThoughtSpot (коммерческий) | 5-7 дней | $$$$ | Отличное | Vendor lock-in |
| Custom LLM + FastAPI | 14+ дней | Средняя | Настраиваемое | Полный контроль |

## 9. Open questions

1. **Какие таблицы доступны в DWH?** — нужно data dictionary для точного описания схемы
2. **Есть ли доступ к ERP (1С/SAP) для выгрузки истории закупок?** — критично для MVP
3. **Какой LLM использовать?** — GPT-4o (облачный) vs SQLCoder (локальный) vs гибрид
4. **Требуется ли SSO/авторизация для MVP?** — если demo для owner, вероятно нет
5. **Есть ли Intratec подписка или нужно покупать?** — $348/год доступно
6. **Какой формат отчётности ожидает owner?** — dashboard, chat, или PDF-отчёты?

## Sources

[1] Panintelligence — Traditional BI vs Generative BI — https://panintelligence.com/blog/traditional-bi-vs-generative-bi/ (published 2025-03-17, accessed 2026-07-14)

[2] Streamlit — Databases tutorial — https://docs.streamlit.io/develop/tutorials/databases (accessed 2026-07-14)

[3] Worqlo — Generative BI vs Traditional BI — https://worqlo.com/blog/generative-bi-vs-traditional-bi/ (published 2026-04-22, accessed 2026-07-14)

[4] Mordor Intelligence — Coal Tar Pitch Market — https://www.mordorintelligence.com/industry-reports/coal-tar-pitch-market (published 2026-01-29, accessed 2026-07-14)

[5] Mordor Intelligence — Coal Tar Pitch Market (key players) — https://www.mordorintelligence.com/industry-reports/coal-tar-pitch-market (published 2026-01-29, accessed 2026-07-14)

[6] Google Cloud — Looker Gartner MQ — https://cloud.google.com/blog/products/data-analytics/looker-gartner-analytics-and-business-intelligence-platforms-mq (published 2025-06-19, accessed 2026-07-14)

[7] ThoughtSpot — Press release (Sage) — https://www.thoughtspot.com/press-releases/thoughtspot-redefines-bi-with-expanded-enterprise-grade-ai-offerings (published 2024-01-31, accessed 2026-07-14)

[8] Intratec — Coal Tar Pitch Prices — https://www.intratec.us/solutions/primary-commodity-prices/commodity/coal-tar-pitch-prices (updated 2026-07-06, accessed 2026-07-14)

[9] Argus Media — Coal Price Index Service — https://www.argusmedia.com/en/solutions/products/argus-mccloskeys-coal-price-index-service (accessed 2026-07-14)

[10] Kpler — Commodities intelligence — https://www.kpler.com/product/commodities (accessed 2026-07-14)

[11] Worqlo — GenBI adoption stats — https://worqlo.com/blog/generative-bi-vs-traditional-bi/ (published 2026-04-22, accessed 2026-07-14)

[12] Worqlo — GenBI migration strategy — https://worqlo.com/blog/generative-bi-vs-traditional-bi/ (published 2026-04-22, accessed 2026-07-14)

[13] Wikipedia — Coal tar — https://en.wikipedia.org/wiki/Coal_tar (accessed 2026-07-14)

[14] Wikipedia.ru — Каменноугольная смола — https://ru.wikipedia.org/wiki/Каменноугольная_смола (accessed 2026-07-14)

[15] Wikipedia.ru — Пек — https://ru.wikipedia.org/wiki/Пек (accessed 2026-07-14)

[16] Wikipedia — Aluminium smelting — https://en.wikipedia.org/wiki/Aluminium_smelting (accessed 2026-07-14)

[17] Streamlit — Chat apps tutorial — https://docs.streamlit.io/develop/tutorials/chat-and-llm-apps/build-conversational-apps (accessed 2026-07-14)

[18] Vanna AI — GitHub — https://github.com/vanna-ai/vanna (published Feb 2026, accessed 2026-07-14)

[19] SQLCoder — GitHub — https://github.com/defog-ai/sqlcoder (accessed 2026-07-14)

[20] LangChain — RAG docs — https://docs.langchain.com/oss/python/deepagents/rag (accessed 2026-07-14)

[21] C3 AI — Steel value chain — https://c3.ai/customers/steel-company-transforms-value-chain-with-ai/ (published 2024-2025, accessed 2026-07-14)

[22] C3 AI — Steel sales insights — https://c3.ai/customers/a-large-steel-manufacturer-enhanced-sales-insights-with-c3-generative-ai/ (published 2024-2025, accessed 2026-07-14)

[23] C3 AI — Mining predictive maintenance — https://c3.ai/customers/minimizing-production-downtime-in-mining/ (published 2023-2025, accessed 2026-07-14)

[24] AI Expert Network — Tata Steel AI — https://aiexpert.network/case-study-tata-steels-ai-transformation/ (published Sep 2024, accessed 2026-07-14)

[25] BCG — AI-powered mining — https://www.bcg.com/publications/2026/the-ai-powered-mining-and-metals-company (published Dec 2025, accessed 2026-07-14)

[26] ProcurementAIagents — Mining & Metals — https://procurementaiagents.com/industry/procurement-ai-for-mining-metals (published Apr 2026, accessed 2026-07-14)

[27] Hackett Group — Procurement AI agenda — https://www.thehackettgroup.com/the-hackett-group-reports-rapid-progress-in-procurements-ai-agenda/ (published 2026, accessed 2026-07-14)

[28] AIMultiple — AI procurement (Pentair/Sievo) — https://aimultiple.com/ai-procurement (published Jun 2026, accessed 2026-07-14)

[29] McKinsey — AI supply chain in metals — https://www.mckinsey.com/industries/metals-and-mining/our-insights/succeeding-in-the-ai-supply-chain-revolution (accessed 2026-07-14)

[30] ThoughtSpot — Agentic Analytics — https://www.thoughtspot.com/ (published 2025-2026, accessed 2026-07-14)

[31] NewFangled — GenBI vs Traditional BI — https://newfangled.io/blog/generative-bi-vs-traditional-bi-comparison/ (published 2023-10-25, accessed 2026-07-14)

[32] Querio.ai — Gartner MQ 2024-2025 — https://querio.ai/articles/gartner-magic-quadrant-analytics-business-intelligence-platforms-2024-2025 (published 2026-02-06, accessed 2026-07-14)
