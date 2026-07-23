---
title: "Каталог источников данных"
type: spec
created: 2026-07-20
updated: 2026-07-20
sources:
  - data/sample/
  - data/DATA_SPEC.md
  - backend/services/db.py
tags: [sources, data, catalog]
---

# Каталог источников данных

Все источники данных GenBI: SQLite база, CSV-семплы, внешние API, конфигурация.

## SQLite база данных

| Файл | Описание | Таблиц |
|------|----------|--------|
| `pitch_bi.db` | Основная БД проекта | 17 |

## CSV-семплы (data/sample/)

| Файл | Таблица | Записей | Описание |
|------|---------|--------|----------|
| `purchases.csv` | purchases | ~100 | Закупки каменноугольного пека (КУП) |
| `petroleum_coke.csv` | petroleum_coke | ~50 | Закупки нефтяного кокса |
| `quality.csv` | quality | ~100 | Данные качества сырья |
| `suppliers.csv` | suppliers | 12 | Справочник поставщиков |
| `inventory.csv` | inventory | ~50 | Остатки на складах |
| `logistics.csv` | logistics | ~50 | Трекинг поставок |
| `contracts.csv` | contracts | ~20 | Контракты с поставщиками |
| `contract_pricing_formulas.csv` | contract_pricing_formulas | 6 | Формулы ценообразования |
| `market_prices.csv` | market_prices | ~50 | Рыночные цены |
| `budget_plan.csv` | budget_plan | ~30 | План бюджета |
| `production_plan.csv` | production_plan | ~20 | План производства |
| `exchange_rates.csv` | exchange_rates | 46 | Курсы валют (USD/RUB, EUR/RUB, USD/CNY) |
| `lme_prices.csv` | lme_prices | 55 | Котировки LME |
| `production_log.csv` | production_log | 23 | Журнал инцидентов производства |
| `baaninfo_prices.csv` | baaninfo_prices | 30 | Котировки BaanInfo |
| `argus_prices.csv` | argus_prices | 26 | Котировки Argus Media |
| `global_trade_flows.csv` | global_trade_flows | 17 | Торговые потоки алюминия |

## Внешние источники

| Источник | Тип | Использование |
|----------|-----|---------------|
| OpenAI GPT-4o | API | NL→SQL движок (ai_service.py) |
| Exa Search | API | Веб-поиск для дайджеста |
| Firecrawl | API | Скрейпинг новостей для дайджеста |
| LME | API/CSV | Котировки алюминия на Лондонской бирже |
| Argus Media | API/CSV | Котировки пека и кокса |
| BaanInfo | API/CSV | Котировки пека и кокса |

## Конфигурация

| Файл | Описание |
|------|----------|
| `.env` | Переменные окружения (не коммитить) |
| `.env.example` | Шаблон переменных окружения |
| `.mcp.json` | Конфигурация MCP-серверов (Exa, Firecrawl) |

## SQL-паттерны

См. [[specs/sql-patterns]] для типовых запросов к этим источникам.

## Связи

- CSV-семплы импортируются в SQLite через `scripts/create_full_db.py`
- SQLite используется всеми backend-сервисами через `backend/services/db.py`
- Frontend обращается к SQLite через REST API (backend/routers/)
- Внешние API используются только через backend services
