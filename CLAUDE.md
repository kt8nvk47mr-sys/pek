# GenBI — Generative BI для снабжения алюминиевого производства

## Описание проекта

GenBI — аналитическая система для департамента обеспечения сырья алюминиевой компании. Анализирует закупки каменноугольного пека (КУП) и нефтяного кокса — сырья для производства алюминия.

**Стек:**
- **Backend**: FastAPI + Python 3.14+ + SQLite + OpenAI GPT-4o
- **Frontend**: React 18 + TypeScript + Tailwind CSS + Recharts + Vite
- **AI**: NL→SQL движок через OpenAI GPT-4o (30+ few-shot примеров)
- **Тесты**: 62 pytest-теста для pricing engine
- **Данные**: 17 таблиц SQLite, 17 датасетов (6 MVP + 5 Post-MVP + 3 внешних + 2 витрины + 1 торговые потоки)

---

## Архитектура агентской системы

Гибридная агентская система: **MiMoCode как оркестратор**, агенты — `.claude/agents/*.md`. Вариант (b) из grilling-сессии.

```
Пользователь
    │
    ▼
Оркестратор (router)                    ← .claude/agents/orchestrator.md
    │
    ├──→ Бизнес-агенты (аналитика)       ← 7 агентов
    │    ├── analitik-zakupok            ← закупки, цены, контракты
    │    ├── cenovik                     ← формулы ценообразования
    │    ├── logist                      ← логистика, доставка, задержки
    │    ├── spec-po-kachestvu           ← качество, ТУ, рекламации
    │    ├── risk-analitik               ← риски, HHI, диверсификация
    │    ├── planovschik                 ← баланс сырья, запасы, прогноз
    │    └── budgetnik                   ← бюджет, savings, отчётность
    │
    ├──→ Технические агенты (код)        ← 6 агентов
    │    ├── backend-dev                 ← FastAPI, роутеры, сервисы
    │    ├── frontend-dev                ← React, компоненты, UI
    │    ├── data-inzhener               ← БД, данные, миграции
    │    ├── test-inzhener               ← pytest, тесты, валидация
    │    ├── test-writer                 ← генерация тестов из wiki/specs
    │    ├── code-reviewer               ← ревью кода по ADR
    │    └── deploy-agent                ← сборка, окружение, деплой
    │
    ├──→ Wiki-maintainer                 ← единственный писатель в wiki/
    │
    └──→ Команды-оркестраторы            ← 4 пайплайна
         ├── daily-briefing              ← утренний брифинг (6 агентов)
         ├── risk-check                  ← проверка рисков (3 агента)
         ├── quarterly-review            ← квартальный обзор (4 агента)
         └── develop-feature             ← разработка фичи (3 агента)
```

**Итого: 16 агентов + 4 команды-оркестратора.**

---

## Бизнес-агенты

| Агент | Таблицы | Зоны |
|-------|---------|------|
| `analitik-zakupok` | purchases, contracts, market_prices, suppliers | Закупки, цены, тренды, контракты |
| `cenovik` | contract_pricing_formulas, market_prices, purchases | Формулы, sensitivity, comparison |
| `logist` | logistics, purchases, suppliers | Доставка, задержки, ETA |
| `spec-po-kachestvu` | quality, purchases, suppliers | Качество, ТУ, рекламации |
| `risk-analitik` | purchases, suppliers, contracts, logistics | HHI, диверсификация, риски |
| `planovschik` | inventory, production_plan, purchases | Баланс сырья, запасы, прогноз |
| `budgetnik` | budget_plan, purchases, contracts | Бюджет vs факт, savings |

**Формат ответа бизнес-агентов:** краткий вывод + SQL-запрос + таблица данных + рекомендация.

---

## Технические агенты

| Агент | Зона | Стек |
|-------|------|------|
| `backend-dev` | `backend/` | Python, FastAPI, SQLite, OpenAI |
| `frontend-dev` | `frontend/src/` | React, TypeScript, Tailwind, Recharts |
| `data-inzhener` | `data/`, `generate_data.py` | SQLite, CSV, валидация |
| `test-inzhener` | `backend/tests/` | pytest, in-memory SQLite |
| `test-writer` | `backend/tests/` | pytest, генерация из wiki/specs |
| `code-reviewer` | весь проект | ADR-ревью, паттерны |
| `deploy-agent` | `start.bat`, `.env`, `requirements.txt` | сборка, миграции |

**Формат ответа технических агентов:** что делаю + какие файлы + код + как проверить.

---

## Wiki-maintainer

Единственный агент, который пишет в `wiki/`. Все остальные только читают.

**Протоколы:**
- **Ingest** — создание/обновление wiki-страниц из исходников (file path/glob → read → create/update → index.md → log.md)
- **Query** — NL-вопрос → ответ с `[[wiki/page]]` цитатами
- **Lint** — аудит целостности: противоречия, orphan-страницы, дрифт

**Структура wiki:**
```
wiki/
├── domains/     ← доменные модели (pitch, coke, suppliers, quality, ...)
├── code/        ← обзоры кода (backend-overview, ai-service, pricing-engine, ...)
├── adr/         ← архитектурные решения (ADR-NNN)
├── specs/       ← спецификации фич
├── bugs/        ← баг-фикс доки
├── index.md     ← каталог всех страниц
└── log.md       ← лог операций
```

---

## Порядок запуска агентов

### 1. Через оркестратора (основной путь)

Оркестратор (`orchestrator.md`) получает NL-вопрос от пользователя и:

1. **Определяет домен** по ключевым словам из routing table
2. **Формулирует промпт** для целевого агента (или агентов)
3. **Вызывает агентов** через Actor tool
4. **Синтезирует ответ** с wiki-цитатами

**Single-agent вопрос** (один домен):
```
Пользователь → оркестратор → 1 агент через Actor → синтез → ответ
```

**Multi-agent вопрос** (2+ домена):
```
Пользователь → оркестратор → N агентов параллельно через Actor → синтез → ответ
```

Пример multi-agent:
```
"сколько стоит доставка с учётом брака?"
→ cenovik (формулыpricing)
→ logist (фактическая логистика)
→ spec-po-kachestvu (% брака, штрафы)
Все три параллельно.
```

### 2. Через команды-оркестраторы

| Команда | Агенты | Порядок | Время |
|---------|--------|---------|-------|
| `/daily-briefing` | все 6 бизнес-агентов | параллельно → агрегация → отчёт `reports/` | ~2-3 мин |
| `/risk-check` | risk-analitik + spec-po-kachestvu + logist | параллельно → классификация рисков | ~1-2 мин |
| `/quarterly-review` | analitik-zakupok + cenovik + planovschik + budgetnik | параллельно → кросс-анализ | ~3-5 мин |
| `/develop-feature` | backend-dev → frontend-dev → test-inzhener | последовательно | ~5-10 мин |

### 3. Напрямую (без оркестратора)

Можно вызвать агента напрямую через MiMoCode:
```
Используй агента analitik-zakupok для вопроса: "Сколько пека закупили за квартал?"
```

---

## Правила

- **Субагенты не порождают субагентов** — оркестрация только из главного треда
- **Границы ролей** — каждый агент работает со своими таблицами/файлами
- **Отчёты** в `reports/` — не в `knowledge/` или `data/`
- **Валидация** — SQL только SELECT, без мутаций данных
- **Wiki**: пишет только wiki-maintainer, все остальные только читают
- **Wiki Context**: перед работой каждый агент читает страницы из `wiki_context` в frontmatter
- **Создание таблиц**: полный цикл (см. ниже)

### Полный цикл создания новой таблицы

При создании каждой новой таблицы ОБЯЗАТЕЛЬНО выполнить все шаги:

1. **Семпл CSV** — `data/sample/<table>.csv` (реалистичные данные, ≥10 строк)
2. **Описание в DATA_SPEC.md** — § с полным описанием полей, типов, примеров
3. **Структура в database.md** — таблица колонок + типов
4. **Связи** — добавить в DATA_SPEC.md (секция "Связи между датасетами")
5. **Mermaid ER-диаграмма** — обновить `wiki/specs/data-model.md`
6. **Скрипт создания** — обновить `scripts/create_full_db.py` (CREATE TABLE + импорт)
7. **Gap-analyst** — обновить таблицу агентов в `.claude/agents/gap-analyst.md`
8. **Лог wiki** — запись в `wiki/log.md`
9. **Пересоздать БД** — `python scripts/create_full_db.py`
10. **Память проекта** — обновить MEMORY.md

---

## Структура проекта

```
PEK/
├── backend/
│   ├── main.py              ← точка входа, CORS, 15 роутеров
│   ├── models.py            ← Pydantic модели
│   ├── routers/             ← 15 роутеров (purchases, quality, chat, pricing, negotiations, ...)
│   ├── services/            ← бизнес-логика
│   │   ├── ai_service.py    ← NL→SQL движок (GPT-4o + few-shot)
│   │   ├── data_service.py  ← CRUD, аналитика, KPI
│   │   ├── pricing_service.py ← pricing engine (599 строк)
│   │   ├── forecast_service.py ← Holt-Winters
│   │   ├── budget_service.py ← бюджет vs факт
│   │   ├── alerts_service.py ← алерты
│   │   ├── virtual_opponent.py ← виртуальный оппонент (Digital Twin)
│   │   ├── strategy_service.py ← генерация стратегий
│   │   └── nlp_analysis.py  ← NLP-анализ стенограмм
│   ├── integrations/
│   │   └── whisper_service.py ← STT (Speech-to-Text)
│   └── tests/               ← 62 pytest-теста
├── frontend/
│   ├── src/
│   │   ├── App.tsx          ← маршрутизация
│   │   ├── api/client.ts    ← Axios API клиент
│   │   ├── pages/           ← 20 страниц (Dashboard, Negotiations, Training, ...)
│   │   └── components/      ← 15 компонентов (Dashboard, Chat, Pricing, ...)
│   └── dist/                ← собранный frontend
├── rss_digest/              ← алюминиевый дайджест (RSS + Playwright)
├── wiki/                    ← wiki-база знаний (git-tracked)
├── .claude/
│   ├── agents/              ← 16 markdown-агентов
│   ├── commands/            ← 4 команды-оркестратора
│   └── reports/             ← генерируемые отчёты
├── data/                    ← БД, датасеты, валидаторы
├── knowledge/               ← доменные документы
├── generate_data.py         ← генерация sample-данных
├── pitch_bi.db              ← SQLite БД
├── start.bat                ← Windows запуск
└── start.sh                 ← Linux/Mac запуск
```

---

## Цифровой двойник — Модуль переговоров

Модуль подготовки закупщиков к переговорам: каталог оппонентов, NLP-профили, тренировка с AI-оппонентом, стратегии.

**Страницы:** Negotiations (каталог), OpponentDetail (досье, 4 вкладки), Training (чат-симуляция)

**Backend:** `routers/negotiations.py` — 14 эндпоинтов. Сервисы: `virtual_opponent.py`, `strategy_service.py`, `nlp_analysis.py`. Интеграция: `whisper_service.py` (STT).

**Таблицы:** opponents, negotiations, audio_recordings, transcripts, transcript_segments, opponent_profiles, negotiation_strategies, simulation_sessions

**Wiki:** [[domains/digital-twin]]

---

## Graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- For codebase questions, first run `graphify query "<question>"` when graphify-out/graph.json exists. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).

---

## RSS Digest — Алюминиевый дайджест

Ежедневный дайджест новостей для снабженцев алюминиевого производства.

**Поток данных:** RSS-фиды + Playwright-скрейпинг → классификация → дедупликация → сортировка → HTML-шаблон → email.

```bash
cd rss_digest
python main.py --dry-run --verbose  # тестовый запуск
python main.py --cron               # режим cron
```

**Skills:** `digest-scraper` (скрейпинг), `daily-digest` (генерация HTML), `digest-tester` (UX/UI аудит).
