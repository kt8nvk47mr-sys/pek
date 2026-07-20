---
title: Поток данных
type: spec
created: 2026-07-20
updated: 2026-07-20
sources:
  - backend/services/data_service.py
  - backend/services/db.py
  - backend/main.py
  - backend/routers/
  - frontend/src/api/
tags: [данные, pipeline, ETL, SQLite, API, frontend]
---

# Поток данных — GenBI

## Назначение

Описание полного цикла данных: от источников до пользовательского интерфейса.

## Архитектура

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Источники   │     │   SQLite    │     │   Backend   │
│  (CSV/Excel) │────▶│  pitch_bi.db │────▶│  FastAPI    │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                               │
                                               ▼
                                        ┌─────────────┐
                                        │  Frontend   │
                                        │  React SPA  │
                                        └─────────────┘
```

## 1. Источники данных

### Внешние источники

| Источник | Формат | Частота | Данные |
|----------|--------|---------|--------|
| Закупки | CSV/Excel | Ежемесячно | purchase_id, дата, поставщик, объём, цена |
| Качество | CSV | Ежемесячно | analysis_date, pass_tu, замечания |
| Логистика | CSV | Еженедельно | purchase_id, статус, ETA, отклонения |
| Склады | CSV | Еженедельно | date, plant, warehouse, volume_tons |
| Рыночные цены | API/CSV | Ежемесячно | date, region, price_rub_per_ton |
| Бюджет | Excel | Ежеквартально | year, category, item, planned_amount |
| Контракты | CSV | По изменению | contract_id, supplier_id, date_end, status |

### Внутренние источники

| Источник | Механизм | Данные |
|----------|----------|--------|
| Chat (NL→SQL) | OpenAI API | Вопросы пользователей → SQL → ответы |
| RSS-дайджест | RSS/Scrape | Новости отрасли |
| Формулы pricing | Загрузка .docx | Формулы ценообразования |

## 2. Хранение (SQLite)

### База данных: `pitch_bi.db`

> Примечание: указанные количества записей — семплы для разработки. Реальный объём данных определяется источниками.

| Таблица | Записей (семпл) | Описание |
|---------|---------|----------|
| `purchases` | ~500 | Закупки пека и кокса |
| `quality` | ~300 | Результаты анализа качества |
| `logistics` | ~200 | Трекинг поставок |
| `inventory` | ~100 | Остатки на складах |
| `contracts` | ~50 | Контракты с поставщиками |
| `market_prices` | ~60 | Рыночные котировки |
| `budget_plan` | ~100 | Бюджетные планы |
| `production_plan` | ~24 | План производства |
| `petroleum_coke` | ~50 | Данные по коксу |
| `contract_pricing_formulas` | ~30 | Формулы ценообразования |

### Подключение

```python
# backend/services/db.py
DB_PATH = Path(__file__).parent.parent.parent / "pitch_bi.db"

def get_connection() -> sqlite3.Connection:
    return sqlite3.connect(str(DB_PATH), check_same_thread=False)
```

## 3. Backend (FastAPI)

### Роутеры (14 шт.)

| Роутер | Префикс | Описание |
|--------|---------|----------|
| `purchases` | `/api/purchases` | CRUD закупок |
| `quality` | `/api/quality` | Качество |
| `suppliers` | `/api/suppliers` | Поставщики |
| `chat` | `/api/chat` | NL→SQL чат |
| `analytics` | `/api/analytics` | Аналитика |
| `inventory` | `/api/inventory` | Склады |
| `logistics` | `/api/logistics` | Логистика |
| `coke` | `/api/coke` | Нефтяной кокс |
| `pricing` | `/api/pricing` | Ценообразование |
| `export` | `/api/export` | Экспорт данных |
| `forecast` | `/api/forecast` | Прогнозирование |
| `alerts` | `/api/alerts` | Алерты |
| `budget` | `/api/budget` | Бюджет |
| `contracts` | `/api/contracts` | Контракты |
| `digest` | `/api/digest` | Дайджест |

### Инлайн-эндпоинты

| Эндпоинт | Описание |
|----------|----------|
| `GET /api/kpi` | KPI-метрики (с фильтрами) |
| `GET /api/schema` | Описание схемы БД |
| `GET /health` | Health check |
| `GET /metrics` | Метрики сервера |

### Middleware

1. **CORS** — настройка через `CORS_ORIGINS` env
2. **Rate limiting** — 10 req/min/IP для `/api/chat`
3. **Request logging** — request ID, timing, error classification

## 4. Frontend (React SPA)

### Компоненты

| Компонент | Страница | Описание |
|-----------|----------|----------|
| `Dashboard` | `/` | KPI, тренды, прогноз |
| `Purchases` | `/purchases` | CRUD закупок |
| `Quality` | `/quality` | Результаты анализа |
| `Inventory` | `/inventory` | Остатки на складах |
| `Logistics` | `/logistics` | Трекинг поставок |
| `Analytics` | `/analytics` | Аналитика и сравнения |
| `Pricing` | `/pricing` | Формулы, калькулятор, backtest |
| `Budget` | `/budget` | Бюджет vs факт |
| `Chat` | `/chat` | AI-ассистент |
| `WorldMap` | `/worldmap` | Мировые потоки |

### API-клиент

```typescript
// frontend/src/api/
const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export async function fetchKpi(params?: KpiParams) {
  const query = new URLSearchParams(params).toString()
  return fetch(`${API_BASE}/api/kpi?${query}`).then(r => r.json())
}
```

### Хуки

| Хук | Назначение |
|-----|------------|
| `useKpi()` | KPI-метрики |
| `usePriceTrend(months)` | Тренд цен |
| `useInventory(page, size, filters)` | Остатки |
| `useLogistics(page, size, filters)` | Логистика |
| `useBudget(year)` | Бюджет |
| `useChatMutation()` | Отправка вопроса |

## 5. Кеширование

| Кеш | TTL | Описание |
|-----|-----|----------|
| `get_schema_description` | 60 сек | Описание схемы БД |
| `get_all_alerts` | Dynamic | Алерты (без кеша — динамические) |
| `load_knowledge` | 60 сек | Wiki-знания |
| `get_supplier_comparison` | 60 сек | Сравнение поставщиков |

## 6. Безопасность

| Мера | Описание |
|------|----------|
| SQL-валидация | Whitelist SELECT, запрет DDL/DML |
| Параметризация | `?` вместо f-string |
| Rate limiting | 10 req/min/IP для chat |
| CORS | Настройка через env |
| Max upload | 1MB для файлов |
| Max question | 4000 символов |

## См. также

- [[code/database]] — схема БД
- [[code/routers]] — обзор роутеров
- [[code/backend-overview]] — архитектура backend
- [[code/frontend-overview]] — архитектура frontend
