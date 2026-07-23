---
title: Routers — обзор API-эндпоинтов
type: code
created: 2026-07-16
updated: 2026-07-16
sources:
  - backend/routers/
tags: [routers, api, endpoints, rest]
---

# Routers — обзор API-эндпоинтов

15 роутеров подключаются в `main.py` с префиксами `/api/...`.

## Сводная таблица

| Роутер | Префикс | Кол-во | Описание |
|--------|---------|--------|----------|
| purchases | `/api/purchases` | 2 | Закупки КУП |
| quality | `/api/quality` | 1 | Качество |
| suppliers | `/api/suppliers` | 2 | Поставщики |
| chat | `/api/chat` | 1 | NL→SQL AI |
| analytics | `/api/analytics` | 4 | Аналитика |
| inventory | `/api/inventory` | 1 | Склад |
| logistics | `/api/logistics` | 1 | Логистика |
| coke | `/api/coke` | 2 | Нефтяной кокс |
| pricing | `/api/pricing` | 10 | Ценообразование |
| export | `/api/export` | 1 | Экспорт CSV/XLSX |
| forecast | `/api/forecast` | 3 | Прогноз |
| alerts | `/api/alerts` | 2 | Алерты |
| budget | `/api/budget` | 1 | Бюджет |
| digest | `/api/digest` | 4 | Дайджест |
| contracts | `/api/contracts` | 2 | Контракты |

**Итого: ~37 эндпоинтов**

## Детальный обзор

### Purchases — Закупки КУП

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Список с фильтрами: page, page_size, status, supplier, date_from, date_to, search |
| GET | `/summary` | Агрегация: общее кол-во, объём, стоимость, средняя цена |

Связано: [[domains/procurement]]

### Quality — Качество

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Данные качества (limit=100) |

Связано: [[domains/quality]]

### Suppliers — Поставщики

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Список активных поставщиков |
| GET | `/comparison` | Сравнение: объём, цена, % прохождения ТУ |

Связано: [[domains/suppliers]]

### Chat — NL→SQL AI

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/` | Body: `{question, model?}` → SQL + ответ + данные |

Детали: [[code/ai-service]]

### Analytics — Аналитика

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/price-trend` | Тренд цен (months=12) |
| GET | `/market-comparison` | Мы vs рынок |
| GET | `/supplier-comparison` | Сравнение поставщиков |
| GET | `/global-flows` | Мировые торговые потоки для SVG-карты |

### Inventory — Склад

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Остатки: material_type, plant, search, pagination |

### Logistics — Логистика

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Трекинг: status, transporter, date_from/to, search, pagination |

Связано: [[domains/logistics]]

### Coke — Нефтяной кокс

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Список закупок кокса (pagination) |
| GET | `/summary` | Агрегация по типам (sponge/needle/fuel) |

Связано: [[domains/coke]]

### Pricing — Ценообразование

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/formulas` | Список формул (contract_id?, supplier_id?) |
| GET | `/formulas/{formula_id}` | Одна формула по ID |
| POST | `/calculate` | Расчёт цены: `{contract_id, volume_tons, market_indices?}` |
| POST | `/sensitivity` | Sensitivity: `{contract_id, volume_tons, delta_pct?, parameters?}` |
| POST | `/backtest` | Backtest: `{contract_id, volume_tons, months?}` |
| POST | `/compare` | Сравнение: `{contract_ids[], volume_tons, market_indices?}` |
| GET | `/volume-discount/{contract_id}` | Анализ объёмных скидок |
| GET | `/export-parity` | Экспортный паритет |
| GET | `/netback` | Нетбэки |
| POST | `/upload-formula` | Загрузка формулы из .docx |

Детали: [[code/pricing-engine]]

### Export — Экспорт данных

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/{table_name}` | Экспорт таблицы в CSV/XLSX. 10 таблиц. Фильтры: status, material_type, supplier |

### Forecast — Прогноз

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/pitch` | Прогноз пека (months=6) |
| GET | `/coke` | Прогноз кокса |
| GET | `/market` | Прогноз рыночной цены |

Алгоритм: Holt's linear trend (экспоненциальное сглаживание).

### Alerts — Алерты

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Все активные алерты |
| GET | `/summary` | Сводка: count by critical/warning/info |

Типы: inventory_low, delivery_delayed, price_deviation.

### Budget — Бюджет

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Бюджет vs факт (year=2025) |

Связано: [[domains/budget]]

### Digest — Дайджест

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/generate` | Генерация HTML-дайджеста (RSS + market data) |
| GET | `/view` | HTML для iframe |
| GET | `/market` | Только рыночные данные |
| GET | `/news` | Новости по темам (topics?) |

Зависит от внешнего модуля `rss_digest/`.

### Contracts — Контракты

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Список контрактов с фильтрами |
| POST | `/` | Создание нового контракта |

Связано: [[domains/procurement]] · [[code/pricing-engine]]

Связанные страницы: [[code/backend-overview]] · [[code/ai-service]] · [[code/pricing-engine]]
