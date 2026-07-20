# План улучшений GenBI

> Сформирован: 2026-07-19, обновлён: 2026-07-20 (аудит Раунда 4)

---

## Раунд 1: Завершённые (45/45)

### Критичные (безопасность) — ✅ Все выполнены

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| C1 | Год 2025 захардкожен в Budget | `useBudget(new Date().getFullYear())` | `Budget.tsx:24` |
| C2 | `run_query()` принимает произвольный SQL без валидации | Whitelist SELECT + запрет DDL/DML | `data_service.py` |
| C2b | f-string инъекции в `get_quality`, `get_petroleum_coke` | Parameterized queries | `data_service.py` |
| C3 | CORS `*` — доступ с любого домена | `CORS_ORIGINS` env variable | `main.py`, `.env.example` |
| C4 | Нет тестов кроме pricing | Тесты для data_service, ai_service, alerts_service | `backend/tests/` |
| C5 | SQL-инъекция через f-string в `run_query()` — `DROP` обходится переносом строки | `re.search(r'\b(DROP\|DELETE\|...)\b', sql_upper)` | `data_service.py` |
| C6 | SQL-инъекция в `forecast_service._monthly_avg()` — f-string для table/date_col/price_col | Whitelist допустимых таблиц/колонок | `forecast_service.py` |
| C7 | SQL-инъекция в `budget_service` — year интерполируется через f-string | Параметризовать через `?` | `budget_service.py` |
| C8 | `upload-formula` принимает файл без ограничения размера | `max_size=1MB` | `pricing.py` |
| C9 | `ChatRequest.question` без `max_length` — мегабайт текста в OpenAI | `max_length=4000` | `models.py` |

### Высокий приоритет — ✅ Все выполнены

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| H1 | Нет error-состояний в 5 компонентах | Добавлен `isError` + `ErrorState` | `FormulasTab`, `CalculatorTab`, `BacktestTab`, `CompareTab` |
| H2 | `EmptyState` и `ErrorState` — мёртвый код | Используются в Pricing tabs | `shared/ErrorState.tsx` |
| H3 | Logistics status counts считают только страницу | `GET /logistics/counts` + `count_logistics_by_status()` | `data_service.py`, `logistics.py`, `Logistics.tsx` |
| H4 | Нет 404-маршрута | Catch-all route + `NotFound.tsx` | `App.tsx`, `NotFound.tsx` |
| H5 | Экспорт не обрабатывает ошибки сервера | fetch + blob + проверка Content-Type | `exportTable.ts` |
| H6 | Разный стиль loading (3 спиннера) | Loader в `pricing/shared.tsx` уже унифицирован | — |
| H7 | 4 агента без `wiki_context` | Добавлен wiki_context в frontmatter | `.claude/agents/` |
| H8 | `ChatRequest.model` принимает любую строку | Whitelist допустимых моделей | `models.py` |
| H9 | `export.py` — баг приоритета операторов: `and` > `or` | Исправить скобки | `export.py` |
| H10 | `export.py` — `df` используется до присваивания при ошибке | Инициализировать `df = None` | `export.py` |
| H11 | `generate_answer()` создаёт новый OpenAI клиент на каждый запрос | Module-level singleton | `ai_service.py` |
| H12 | `print()` в `data_service.py:64` — SQL-ошибки в stdout | `logging.warning` | `data_service.py` |
| H13 | Нет rate limiting на `/api/chat` — потратить весь бюджет OpenAI | In-memory rate limiter (10 req/min/IP) | `main.py` |

### Средний приоритет — ✅ Все выполнены

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| M1 | Оркестратор не интегрирован в workflow | Создана команда `/orchestrator` с dispatch protocol | `.claude/commands/orchestrator.md` |
| M2 | REDESIGN_SPEC.md не реализован | Удалён (неактуален) | `frontend/REDESIGN_SPEC.md` |
| M3 | `useDebounce` хрупок (onChange в deps) | `onChange` через ref | `useDebounce.ts` |
| M4 | Budget детализация без пагинации | Client-side Pagination (PAGE_SIZE=20) | `Budget.tsx` |
| M5 | WorldMap захардкоженные координаты | Дополнены координаты по данным из БД | `WorldMap.tsx` |
| M6 | `SensitivityTornado` содержит `any` | Заменён на `SensitivityItem` | `SensitivityTornado.tsx` |
| M7 | Нет e2e тестов | Smoke-тесты API (32 теста) | `backend/tests/test_api_smoke.py` |
| M8 | `quality.py` — `limit` без верхней границы (`?limit=999999`) | `le=200` | `quality.py` |
| M9 | `analytics.py` — `months` без ограничения | `ge=1, le=60` | `analytics.py` |
| M10 | `_clean()` дублируется в `data_service.py` и `budget_service.py` | Импорт из `data_service` | `budget_service.py` |
| M11 | `PAGE_SIZE = 20` продублирован в 3 компонентах | `lib/constants.ts` | `Inventory.tsx`, `Logistics.tsx`, `Budget.tsx` |
| M12 | `LOGISTICS_COSTS` захардкожены в `pricing.py` | `LOGISTICS_COSTS` env variable (JSON) | `pricing.py`, `.env.example` |
| M13 | Hardcoded `fx_rate = 85` в `netback` | Вычисляется из `market_prices` (RUB/USD) | `pricing.py` |
| M14 | `EmptyState` импортируется нигде — мёртвый код | Удалён | `shared/EmptyState.tsx` |
| M15 | `useBudget` default `year = 2025` захардкожен в хуке | `year = new Date().getFullYear()` | `hooks/index.ts` |

### Низкий приоритет — ✅ Все выполнены

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| L1 | `KPICard` icon: `LucideIcon \| string` — строка не используется | Убран строковый тип | `KPICard.tsx` |
| L2 | `ChartCard` внутри Dashboard, но reusable | Вынесен в `shared/ChartCard.tsx` | `Dashboard.tsx`, `shared/ChartCard.tsx` |
| L3 | Dashboard не показывает loading/error | Добавлены `loading` проп + `ErrorState` | `Dashboard.tsx` |
| L4 | Нет `aria-label` на icon-only кнопках (6 мест) | Добавить `aria-label` | `Layout.tsx`, `AlertsPanel.tsx`, `ExportButton.tsx`, `SearchInput.tsx` |
| L5 | Нет `role="navigation"` на пагинации | Добавить `role` + `aria-label` | `Pagination.tsx` |
| L6 | Dark mode ломается на `<select><option>` | `dark:[&>option]:` варианты | `Inventory.tsx`, `Logistics.tsx`, `FormulasTab.tsx` |
| L7 | Графики в BacktestTab/CompareTab игнорируют dark mode для grid | Использовать `gridColor(dark)` | `BacktestTab.tsx`, `CompareTab.tsx` |
| L8 | Chat.tsx и Logistics.tsx используют index как React key | Уникальные ID | `Logistics.tsx`, `WorldMap.tsx` |
| L9 | `alert()` в `exportTable.ts` для ошибок | `console.error` | `exportTable.ts` |
| L10 | `Button.tsx` — дублирующиеся `transition` классы | Один `transition-all` | `Button.tsx` |
| L11 | Volume input не валидирует min/max | `min={1}` | 3 файла в `pricing/` |

---

## Раунд 2: Аудит агентской системой (2026-07-20)

### Критичные — баги ломающие работу

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| B1 | Backend | SQL-injection в `get_price_trend()` — `months` в f-string | Параметризовать через `?` | `data_service.py:296` | ✅ |
| B2 | Backend | Connection leak — `conn.close()` без try/finally | Обернуть в try/finally | `data_service.py:48` | ✅ |
| B3 | Backend | Memory leak в rate limiter — IP не удаляются | Cleanup старых записей по TTL | `main.py:31-46` | ✅ |
| B4 | Backend | Rate limiter проверяет `/api/chat/` с trailing slash | `rstrip('/')` перед сравнением | `main.py:38` | ✅ |
| B5 | Backend | `validate_sql()` отклоняет CTE (`WITH ... AS`) | Разрешить WITH перед SELECT | `ai_service.py:504` | ✅ |
| B6 | Backend | Export без лимита строк — OOM на больших таблицах | `LIMIT 100000` в export queries | `export.py` | ✅ |
| A1 | Agent | `digest-search` tools не содержит `exa_search` | Добавить в tools frontmatter | `.claude/agents/digest-search.md` | ✅ |
| A2 | Agent | `site-analyzer` tools не содержит `firecrawl_scrape` | Добавить в tools frontmatter | `.claude/agents/site-analyzer.md` | ✅ |
| A3 | Agent | Китайские символы в 3 файлах команд | Заменить на русские | `daily-briefing.md:19`, `risk-check.md:16`, `develop-feature.md:92` | ✅ |

### Высокий приоритет — Backend фичи

| # | Слой | Фича | Описание | Файлы | Статус |
|---|------|------|----------|-------|--------|
| B7 | Backend | Health check | `GET /health` — проверка DB + OpenAI connectivity | `main.py` | ✅ |
| B8 | Backend | TTL-кеш для тяжёлых запросов | `get_schema_description`, `get_all_alerts`, `load_knowledge`, `get_supplier_comparison` — кеш 60 сек | `data_service.py`, `ai_service.py`, `alerts_service.py` | ✅ |
| B9 | Backend | Chat streaming (SSE) | Streaming LLM-ответов через Server-Sent Events — не блокировать worker | `chat.py`, `ai_service.py` | ✅ |
| B10 | Backend | CRUD для alerts | `POST /alerts/{id}/acknowledge`, `DELETE /alerts/{id}` | `alerts.py`, `alerts_service.py` | ✅ |
| B11 | Backend | Router для контрактов | `GET /contracts`, `POST /contracts` — таблица есть, роутера нет | `routers/contracts.py` (новый) | ✅ |
| B12 | Backend | KPI с фильтрами | `GET /api/kpi?date_from=&date_to=&plant=` | `main.py`, `data_service.py` | ✅ |
| B13 | Backend | Quality router — пагинация | `offset`, `limit`, `pass_tu` фильтр, `count` endpoint | `quality.py` | ✅ |
| B14 | Backend | Structured logging | Request ID, timing, error classification | `main.py` | ✅ |
| B15 | Backend | Metrics endpoint | `/metrics` — request count, latency, error rate, OpenAI cost | `main.py` | ✅ |

### Высокий приоритет — Agent system

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| A4 | Agent | `data-inzhener` знает 11 из 17 таблиц | Добавить недостающие 6 таблиц | `.claude/agents/data-inzhener.md` | ✅ |
| A5 | Agent | Orchestrator считает "12 агентов" | Исправить на "16" | `.claude/agents/orchestrator.md:134` | ✅ |
| A6 | Agent | `analitik-zakupok` не ссылается на `pitch.md`/`coke.md` | Добавить в wiki_context | `.claude/agents/analitik-zakupok.md` | ✅ |
| A7 | Agent | `planovschik` не ссылается на `coke.md` | Добавить в wiki_context | `.claude/agents/planovschik.md` | ✅ (уже было) |
| A8 | Agent | `develop-feature` не вызывает `code-reviewer` | Добавить шаг review | `.claude/commands/develop-feature.md` | ✅ |
| A9 | Agent | `daily-briefing` не включает `cenovik` | Добавить вызов cenovik | `.claude/commands/daily-briefing.md` | ✅ |
| A10 | Agent | `risk-check` не включает `cenovik` | Добавить ценовые риски | `.claude/commands/risk-check.md` | ✅ |

### Средний приоритет — Frontend dark mode + сортировка

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| F1 | Frontend | `AutoChart.tsx` — grid/tick цвета захардкожены | Использовать `gridColor(dark)`, `tickColor(dark)` | `AutoChart.tsx:44-46` | ✅ |
| F2 | Frontend | `SensitivityTornado.tsx` — grid/tick захардкожены | Использовать `gridColor(dark)`, `tickColor(dark)` | `SensitivityTornado.tsx:17-21` | ✅ |
| F3 | Frontend | `CalculatorTab.tsx` — grid/tick захардкожены | Использовать `gridColor(dark)`, `tickColor(dark)` | `CalculatorTab.tsx:207-208` | ✅ |
| F4 | Frontend | `shared.tsx` — `StatCard` нет dark: вариантов | Добавить `dark:bg-` модификаторы | `shared.tsx:23-36` | ✅ |
| F5 | Frontend | `WorldMap.tsx` — SVG fill/stroke захардкожены | CSS variables или `dark:[fill:]` | `WorldMap.tsx:95,132,140` | ✅ |
| F6 | Frontend | **Все таблицы без сортировки** | Добавить кликабельные заголовки столбцов | `Inventory.tsx`, `Logistics.tsx`, `Budget.tsx`, `FormulasTab.tsx`, `BacktestTab.tsx`, `CompareTab.tsx` | ✅ |
| F7 | Frontend | Dashboard — KPI не кликабельны | Добавить `Link` на соответствующий модуль | `Dashboard.tsx` | ✅ |
| F8 | Frontend | Dashboard — нет выбора периода | Dropdown для 3/6/12 мес | `Dashboard.tsx` | ✅ |
| F9 | Frontend | Chat теряет историю при навигации | Сохранять в localStorage / Context | `Chat.tsx` | ✅ |
| F10 | Frontend | WorldMap — таблица без пагинации | Добавить пагинацию + поиск | `WorldMap.tsx:160-191` | ✅ |
| F11 | Frontend | FormulaDetailDrawer — нет Escape + focus trap | Добавить keydown handler + focus management | `FormulaDetailDrawer.tsx` | ✅ |
| F12 | Frontend | Dashboard — нет skeleton loading | Использовать `.skeleton` класс (уже определён в CSS) | `Dashboard.tsx` | ✅ |

### Средний приоритет — Responsive + a11y

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| F13 | Frontend | `grid-cols-4` без responsive | `grid-cols-1 sm:grid-cols-2 lg:grid-cols-4` | `CalculatorTab.tsx:51`, `BacktestTab.tsx:46` | ✅ |
| F14 | Frontend | Alerts dropdown `w-[400px]` без max-width | `max-w-[calc(100vw-2rem)]` | `AlertsPanel.tsx:49` | ✅ |
| F15 | Frontend | Sidebar `onMouseEnter` не работает на touch | Добавить pin/lock опцию | `Layout.tsx:169` | ✅ |
| F16 | Frontend | NavLink без `aria-current="page"` | Добавить атрибут | `Layout.tsx:65` | ✅ |
| F17 | Frontend | Кнопки и селекты без `aria-label` | Добавить labels | Множество файлов | ✅ |
| F18 | Frontend | Chat input без label | Добавить `aria-label` | `Chat.tsx:201` | ✅ |

### Низкий приоритет — Новые команды и wiki

| # | Слой | Фича | Описание | Статус |
|---|------|------|----------|--------|
| A11 | Agent | `/monthly-review` | Ежемесячный обзор (есть quarterly, нет monthly) | ✅ |
| A12 | Agent | `/data-validation` | Полная валидация 17 таблиц | ✅ |
| A13 | Agent | `/wiki-lint` | Периодическая проверка wiki на противоречия | ✅ |
| W1 | Wiki | `wiki/specs/digest-system.md` | Описание архитектуры RSS-дайджеста | ✅ |
| W2 | Wiki | `wiki/specs/data-pipeline.md` | Поток данных: источники → CSV → SQLite → API | ✅ |
| W3 | Wiki | `wiki/bugs/*.md` | Документировать 45 исправленных проблем из Раунда 1 | ✅ |
| W4 | Wiki | `wiki/sources/` | Каталог источников (описан в SCHEMA.md, но не создан) | ✅ |

### Nice-to-have — Новые визуализации

| # | Слой | Визуализация | Страница | Статус |
|---|------|-------------|----------|--------|
| V1 | Frontend | Heatmap сезонных закупок | Dashboard | ✅ |
| V2 | Frontend | Treemap структуры расходов | Budget | ✅ |
| V3 | Frontend | Gantt-чарт поставок | Logistics | ✅ |
| V4 | Frontend | Sparklines в таблице остатков | Inventory | ✅ |
| V5 | Frontend | Word cloud новостей | Digest | ✅ |

---

## Раунд 3: Аудит (2026-07-20)

### Критичные — Безопасность

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| R3-C1 | Backend | `run_query()` — нет LIMIT по умолчанию, LLM может сгенерировать `SELECT *` на миллионы строк | `DEFAULT_LIMIT = 100000` + автоматический LIMIT если нет в запросе | `data_service.py:62` | ✅ |
| R3-C2 | Backend | Rate limiter — бесконечный рост `_chat_hits` dict (DoS) | `maxsize=10000` + aggressive cleanup каждые 60 сек | `main.py:40-73` | ✅ |
| R3-C3 | Backend | Export без auth — mass data exfiltration | Rate limit на export (10 req/min/IP) | `export.py:29` | ✅ |
| R3-C4 | Agent | Секреты `.env` заложены в git | `.gitignore` → `.env`, `.env.example` с плейсхолдерами | `.gitignore`, `.env.example` | ✅ |

### Критичные — Надёжность

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| R3-R1 | Frontend | Нет global ErrorBoundary — Layout упадёт → белый экран | Обернуть Layout в ErrorBoundary | `App.tsx`, `main.tsx` | ✅ |
| R3-R2 | Backend | `check_same_thread=False` без WAL mode | `PRAGMA journal_mode=WAL` при подключении | `db.py:10` | ✅ |
| R3-R3 | Frontend | Dashboard KPI `href` ведут на несуществующие роуты (404) | Убрать href или добавить роуты `/analytics`, `/quality` | `Dashboard.tsx:97-128` | ✅ |
| R3-R4 | Frontend | Budget деление на ноль — `total_fact / total_planned` | Guard: `total_planned ? ... : 0` | `Budget.tsx:103` | ✅ |
| R3-R5 | Backend | NaN в JSON от `budget_service` — `NaN` propagation | `_clean()` на `planned_amount` перед делением | `budget_service.py:86` | ✅ |

### Высокий приоритет — Backend

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| R3-B1 | Backend | `validate_sql()` дублирует `_FORBIDDEN_SQL` — два механизма | Объединить: `validate_sql()` → единственный entry point | `data_service.py:56`, `ai_service.py:504` | ✅ |
| R3-B2 | Backend | N+1 queries в `pricing_service.compare_formulas()` | Один запрос `WHERE contract_id IN (...)` | `pricing_service.py:499` | ✅ |
| R3-B3 | Backend | N+1 queries в `pricing_router.get_formula()` — O(N) scan | `load_formulas(formula_id=...)` — SQL WHERE | `pricing.py:134` | ✅ |
| R3-B4 | Backend | `alerts_service.get_all_alerts()` — 4 соединения на запрос | Один запрос с UNION ALL | `alerts_service.py:186` | ✅ |
| R3-B5 | Backend | `CREATE TABLE IF NOT EXISTS` при каждом запросе alerts | Вызвать один раз при старте | `alerts_service.py:16` | ✅ |
| R3-B6 | Backend | Hardcoded `USD/RUB = 85` в SQL backtest | Берётся из `exchange_rates` | `pricing.py:448` | ✅ |
| R3-B7 | Backend | `_FORBIDDEN_SQL` не блокирует `ATTACH/DETACH/UNION` | Добавить в regex | `data_service.py:56` | ✅ |
| R3-B8 | Backend | `contracts.py` — hardcoded column list без FK checks | `df.to_dict()` вместо `dict(zip(...))` | `contracts.py:48` | ✅ |
| R3-B9 | Backend | Inconsistent pagination: quality — `limit/offset`, остальные — `page/page_size` | Привести к единому формату `page/page_size` | `quality.py` | ✅ |

### Высокий приоритет — Frontend

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| R3-F1 | Frontend | `SortIcon` / `SidebarContent` — inline组件 в render | Вынести из тела компонента | `Inventory.tsx`, `Logistics.tsx`, `Budget.tsx`, `Layout.tsx` | ✅ |
| R3-F2 | Frontend | `useDebounce` — таймер не очищается при unmount | `return () => clearTimeout(tickerRef.current)` | `useDebounce.ts:12` | ✅ |
| R3-F3 | Frontend | `Budget` / `WorldMap` — нет error state | Добавить `isError` + `ErrorState` | `Budget.tsx`, `WorldMap.tsx` | ✅ |
| R3-F4 | Frontend | `Chat` — quick questions не disabled при loading | `disabled={chatMutation.isPending}` | `Chat.tsx:114` | ✅ |
| R3-F5 | Frontend | `exportTable` — Object URL leak при ошибке blob | `try/finally { URL.revokeObjectURL }` | `exportTable.ts:23` | ✅ |
| R3-F6 | Frontend | `KPICard` loading detection через `value === '---'` | Убрать магическую строку | `KPICard.tsx:26` | ✅ |

### Средний приоритет — a11y

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| R3-A1 | Frontend | Таблицы без `<caption>` или `aria-label` | Добавить `<caption>` | 6 компонентов с таблицами | ✅ |
| R3-A2 | Frontend | Кнопки сортировки без `aria-sort` | Добавить `aria-sort="ascending/descending"` | `Inventory.tsx`, `Logistics.tsx`, `Budget.tsx` | ✅ |
| R3-A3 | Frontend | `FormulaDetailDrawer` — нет `role="dialog"` + `aria-modal` | Добавить атрибуты | `FormulaDetailDrawer.tsx:33` | ✅ |
| R3-A4 | Frontend | `SearchInput` — нет label для screen reader | Добавить `aria-label` | `SearchInput.tsx:20` | ✅ |

### Средний приоритет — Agent system / Wiki

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| R3-W1 | Agent | Orchestrator: `wiki/ADR/` uppercase → broken на Linux | Заменить на `wiki/adr/` | `orchestrator.md:8` | ✅ |
| R3-W2 | Agent | Orchestrator: "16 агентов" — фактически 19 | Исправить число | `orchestrator.md:134` | ✅ |
| R3-W3 | Wiki | `data-pipeline.md`: несуществующая таблица `alert_states` + китайский текст | Удалить строку | `wiki/specs/data-pipeline.md:74` | ✅ |
| R3-W4 | Wiki | `index.md`: "12 таблиц" — фактически 17 | Исправить | `wiki/index.md:38` | ✅ |
| R3-W5 | Wiki | `data-pipeline.md`: устаревшая статистика строк | Уточнить что это семплы | `wiki/specs/data-pipeline.md:64-71` | ✅ |
| R3-W6 | Agent | `gap-analyst.md`: "11 таблиц" — фактически 17 | Исправить | `gap-analyst.md:38` | ✅ |
| R3-W7 | Agent | `risk-check.md`: "3 параллельных" vs 4 агента | Выровнять | `risk-check.md:75` | ✅ |
| R3-W8 | Agent | `daily-briefing.md`: "6 агентов" vs 7 | Выровнять | `daily-briefing.md:26,70` | ✅ |
| R3-W9 | Wiki | `adr/001-stack-choice.md`: заголовок "vanilla JS", а внутри React | Исправить заголовок | `wiki/adr/001-stack-choice.md` | ✅ |
| R3-W10 | Agent | `.env.example` не содержит `EXA_API_KEY`, `FIRECRAWL_API_KEY` | Добавить плейсхолдеры | `.env.example` | ✅ |

### Низкий приоритет — Code quality

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| R3-Q1 | Frontend | Дублирование `handleSort` + `SortIcon` в 3 компонентах | Вынести в generic `useSortable` hook | `Inventory.tsx`, `Logistics.tsx`, `Budget.tsx` | ✅ |
| R3-Q2 | Frontend | `any` в `useChatMutation` return type (`unknown`) | Заменить на `ChatResponse` | `hooks/index.ts:166` | ✅ |
| R3-Q3 | Backend | `digest.py` — `sys.path` mutation при импорте | Guard: `if _rss_path not in sys.path` (остаточная мутация) | `digest.py:8-10` | ✅ |
| R3-Q4 | Backend | `forecast_service._monthly_avg` — `where` строка без валидации | Whitelist допустимых where-паттернов | `forecast_service.py:27` | ✅ |
| R3-Q5 | Agent | `test-writer` vs `test-inzhener` — дублирование ответственности | Роли уже разделены: writer=создание из спек, inzhener=запуск/поддержка | `test-inzhener.md` | ✅ |
| R3-Q6 | Agent | `data-inzhener.md`: несуществующая `data/templates/` | Удалена строка | `data-inzhener.md:38` | ✅ |
| R3-Q7 | Wiki | `log.md`: не обновлялся 2 дня | Добавлены записи за 2026-07-20 | `wiki/log.md` | ✅ |
| R3-Q8 | Infra | Нет eslint/prettier в frontend | Добавлены lint/format/scripts в package.json | `package.json` | ✅ |

---

## Раунд 4: Аудит (2026-07-20)

### Высокий приоритет — Backend

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| R4-B1 | Backend | Few-shot примеры в `ai_service.py` содержат hardcoded `* 85` FX rate — LLM может усвоить 85 вместо запроса курса из `market_prices` | Заменить `* 85` на подзапрос или комментарий в few-shot | `ai_service.py:424,481` | ✅ |
| R4-B2 | Backend | `budget_service.py` — default `year=2025` захардкожен в сигнатуре функции | `year: int = datetime.now().year` | `budget_service.py:11,143` | ✅ |
| R4-B3 | Backend | `main.py:74` — дублирующийся `from fastapi.responses import JSONResponse` внутри функции (уже импортирован на уровне модуля) | Удалить внутренний импорт | `main.py:74` | ✅ |
| R4-B4 | Backend | `data_service.py:81` — `import logging` внутри блока except. Должен быть на уровне модуля | Вынести `import logging` наверх | `data_service.py:81` | ✅ |
| R4-B5 | Backend | `routers/chat.py:62` — `df.to_dict(orient="records")` без лимита строк в streaming endpoint. 100K строк в JSON — большие затраты памяти | Добавить `MAX_STREAM_ROWS = 10000` + limit | `routers/chat.py:62` | ✅ |

### Средний приоритет — Backend

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| R4-B6 | Backend | `routers/chat.py:73` — `str(e)` в SSE error response утекает внутренние детали ошибки клиенту | Маскировать: `{"type": "error", "message": "Внутренняя ошибка сервера"}` | `routers/chat.py:73` | ✅ |
| R4-B7 | Backend | `pricing_service.py:477` — `calculate_price()` вызывается N раз в цикле backtest, но для fixed формул результат одинаковый каждый месяц | Кешировать результат для fixed формул | `pricing_service.py:477` | ✅ |
| R4-B8 | Backend | `cache.py` — нет лимита на размер `_cache` dict. При большом количестве уникальных вызовов — бесконечный рост памяти | `MAX_CACHE_SIZE = 1000` + evict oldest | `cache.py:6` | ✅ |
| R4-B9 | Backend | `alerts_service.py:16` — `_alert_states_initialized` не thread-safe (race condition при параллельных запросах) | Использовать `threading.Lock` | `alerts_service.py:16` | ✅ |
| R4-B10 | Backend | `ai_service.py:523` — используется только 15 из ~25 few-shot примеров. Остальные 10 отбрасываются | Увеличить лимит до 20 или использовать все | `ai_service.py:523` | ✅ |

### Низкий приоритет — Backend

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| R4-B11 | Backend | `data_service.py:57` — `_FORBIDDEN_SQL` включает `UNION` — может блокировать легитимные CTE с UNION | Убрать `UNION` из regex (UNION сам по себе не опасен) | `data_service.py:57` | ✅ |
| R4-B12 | Backend | `pricing_service.py:572` — `analyze_volume_discounts` не учитывает индексацию в расчёте эффективной цены | Добавить параметр `market_indices` | `pricing_service.py:539` | ✅ |

### Высокий приоритет — Frontend

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| R4-F1 | Frontend | `Layout.tsx:50` — `SidebarContent` всё ещё определён внутри компонента (пересоздаётся при каждом рендере) | Вынести за тело компонента | `Layout.tsx:50` | ✅ |
| R4-F2 | Frontend | `Digest.tsx` — нет error state для `newsError` | Добавить `ErrorState` при ошибке | `Digest.tsx:50` | ✅ |
| R4-F3 | Frontend | `AlertsPanel.tsx:49` — dropdown `w-[400px]` может выйти за viewport на маленьких экранах | Проверить `max-w-[calc(100vw-2rem)]` (уже есть ✓) | `AlertsPanel.tsx:49` | ✅ |

### Средний приоритет — Frontend

| # | Слой | Проблема | Решение | Файлы | Статус |
|---|------|----------|---------|-------|--------|
| R4-F4 | Frontend | `Pricing.tsx` — табы не имеют `role="tablist"` / `role="tab"` / `aria-selected` | Добавить ARIA атрибуты для табов | `Pricing.tsx:36-57` | ✅ |
| R4-F5 | Frontend | `Dashboard.tsx` — heatmap таблица не имеет `<caption>` | Добавить `<caption className="sr-only">` | `Dashboard.tsx:279` | ✅ |

---

## Статус

| Раунд | Выполнено | Всего | Файлов |
|-------|-----------|-------|--------|
| Раунд 1 (2026-07-19) | 45/45 | 45 | 28 |
| Раунд 2 (2026-07-20) | 54/~55 | ~55 | — |
| Раунд 3 (2026-07-20) | 43/43 | 43 | — |
| Раунд 4 (2026-07-20) | 17/17 | 17 | 11 |
| **Итого** | **159/~160** | **~160** | — |

- **TypeScript:** компилируется ✅
- **Backend тесты:** 186/186 ✅
