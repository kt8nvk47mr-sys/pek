---
title: Backend — общая архитектура
type: code
created: 2026-07-16
updated: 2026-07-16
sources:
  - backend/main.py
  - backend/models.py
  - backend/services/db.py
  - backend/services/data_service.py
tags: [backend, fastapi, sqlite, api, архитектура]
---

# Backend — общая архитектура

## Точка входа

`backend/main.py` — FastAPI-приложение **GenBI API** (v1.0.0).

```
FastAPI(title="GenBI API")
├── CORS: allow_origins=["http://localhost:3000"] (configurable via CORS_ORIGINS env)
├── GET /             — health-check
├── GET /api/kpi      — ключевые показатели (data_service.get_kpi_metrics)
├── GET /api/schema   — текстовое описание схемы БД (для AI)
└── 15 роутеров подключаются через app.include_router()
```

## Стек

| Компонент | Технология |
|-----------|-----------|
| Web framework | FastAPI 0.115 |
| ASGI server | Uvicorn 0.30 |
| БД | SQLite (pitch_bi.db) через sqlite3 |
| Data layer | pandas + sqlite3 |
| Валидация | Pydantic 2.9 |
| AI | OpenAI GPT-4o (NL→SQL) |
| Экспорт | openpyxl (XLSX) |
| Парсинг формул | python-docx (.docx) |

## Модели API (`models.py`)

- `ChatRequest(question: str, model: str = "gpt-4o")` — вход chat-запроса
- `ChatResponse(sql: str | None, answer: str, data: list[dict] | None, error: str | None)` — ответ chat

## Сервисы (`services/`)

| Сервис | Назначение |
|--------|-----------|
| [[code/database]] | `db.py` — подключение к SQLite, `get_connection()` |
| `data_service.py` | CRUD + аналитика: покупки, качество, поставщики, склад, логистика, цены, KPI |
| [[code/ai-service]] | `ai_service.py` — NL→SQL движок |
| [[code/pricing-engine]] | `pricing_service.py` — формулы, расчёты, sensitivity, backtest |
| `forecast_service.py` | Прогноз цен (Holt's linear trend, alpha=0.3) |
| `alerts_service.py` | 3 типа алертов: inventory_low, delivery_delayed, price_deviation |
| `budget_service.py` | Бюджет vs факт по кварталам |

## Роутеры

15 роутеров — подробнее в [[code/routers]].

## Зависимости (data flow)

```
main.py
  └── routers/* ──→ services/* ──→ services/db.py ──→ pitch_bi.db
                         │
                         └──→ pandas (DataFrame)
                         └──→ openai (ai_service)
```

Все запросы к БД идут через `get_connection()` из `db.py`. Сервисы не имеют собственного состояния — каждый вызов открывает соединение через `sqlite3.connect()`.

## Паттерны

- **Нет ORM** — прямые SQL-запросы + pandas DataFrame → list[dict]
- **Lazy import** в main.py для KPI и schema (избегает циклических импортов)
- **Без state** — приложение stateless, БД — единственный shared state
- **Фильтры** — строятся через внутренние `_build_*_filters()` хелперы в data_service

Связанные страницы: [[code/routers]] · [[code/ai-service]] · [[code/pricing-engine]] · [[code/database]]
