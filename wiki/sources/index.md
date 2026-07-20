---
title: Каталог источников данных
type: spec
created: 2026-07-20
updated: 2026-07-20
sources:
  - backend/services/data_service.py
  - rss_digest/sources.py
  - config.yaml
tags: [источники, данные, RSS, API, CSV]
---

# Каталог источников данных

## 1. Бизнес-данные (SQLite)

### purchases

| Поле | Описание | Источник |
|------|----------|----------|
| purchase_id | Уникальный ID | Внутренний |
| date | Дата закупки | CSV-импорт |
| supplier_name | Поставщик | CSV-импорт |
| volume_tons | Объём (т) | CSV-импорт |
| price_per_ton | Цена (₽/т) | CSV-импорт |
| total_cost | Итого (₽) | Расчёт |
| currency | Валюта | CSV-импорт |
| status | Статус | CSV-импорт |

### quality

| Поле | Описание | Источник |
|------|----------|----------|
| analysis_date | Дата анализа | CSV-импорт |
| purchase_id | Ссылка на закупку | CSV-импорт |
| pass_tu | Соответствие ТУ (0/1) | CSV-импорт |
| notes | Замечания | CSV-импорт |

### logistics

| Поле | Описание | Источник |
|------|----------|----------|
| purchase_id | Ссылка на закупку | CSV-импорт |
| current_status | Статус | CSV-импорт |
| eta_date | ETA | CSV-импорт |
| deviation_days | Отклонение (дни) | Расчёт |
| deviation_reason | Причина | CSV-импорт |
| transporter | Перевозчик | CSV-импорт |

### inventory

| Поле | Описание | Источник |
|------|----------|----------|
| date | Дата | CSV-импорт |
| plant | Площадка | CSV-импорт |
| warehouse | Склад | CSV-импорт |
| material_type | Тип (pitch/coke) | CSV-импорт |
| volume_tons | Остаток (т) | CSV-импорт |
| min_safety_stock_tons | Мин. запас (т) | CSV-импорт |

### contracts

| Поле | Описание | Источник |
|------|----------|----------|
| contract_id | ID контракта | CSV-импорт |
| supplier_id | Поставщик | CSV-импорт |
| date_end | Дата окончания | CSV-импорт |
| status | Статус | CSV-импорт |
| volume_tons | Объём (т) | CSV-импорт |
| price_per_ton | Цена (₽/т) | CSV-импорт |

### market_prices

| Поле | Описание | Источник |
|------|----------|----------|
| date | Дата | API/CSV |
| region | Регион | API/CSV |
| price_rub_per_ton | Цена (₽/т) | API/CSV |
| source | Источник | API/CSV |

### budget_plan

| Поле | Описание | Источник |
|------|----------|----------|
| year | Год | Excel-импорт |
| category | Категория | Excel-импорт |
| item | Статья | Excel-импорт |
| planned_amount | План (₽) | Excel-импорт |

### production_plan

| Поле | Описание | Источник |
|------|----------|----------|
| month | Месяц | Excel-импорт |
| plant | Площадка | Excel-импорт |
| aluminum_output_tons | Выпуск алюминия (т) | Excel-импорт |
| pitch_demand_tons | Потребность в пеке (т) | Excel-импорт |

### petroleum_coke

| Поле | Описание | Источник |
|------|----------|----------|
| coke_id | ID партии | CSV-импорт |
| date | Дата | CSV-импорт |
| supplier_name | Поставщик | CSV-импорт |
| coke_type | Тип кокса | CSV-импорт |

### contract_pricing_formulas

| Поле | Описание | Источник |
|------|----------|----------|
| contract_id | Ссылка на контракт | Загрузка .docx |
| formula_type | Тип (fixed/floating) | Загрузка .docx |
| formula | Формула | Загрузка .docx |

## 2. RSS-источники (rss_digest/sources.py)

### Отраслевые (приоритет)

| Источник | URL | Тема | Strict |
|----------|-----|------|--------|
| MetalMiner | metalminer.com/feed/ | prices | No |
| Light Metal Age | lightmetalage.com/feed/ | tech | No |
| Mining Technology | mining-technology.com/feed/ | prices | No |

### Commodities

| Источник | URL | Тема | Strict |
|----------|-----|------|--------|
| Investing.com | investing.com/rss/news_14.rss | prices | No |
| Bloomberg | feeds.bloomberg.com/markets/news.rss | prices | No |

### Российские СМИ

| Источник | URL | Тема | Strict |
|----------|-----|------|--------|
| Interfax | interfax.ru/rss.asp | regulatory | Yes |
| ТАСС | tass.ru/rss/v2.xml | regulatory | Yes |
| Коммерсантъ | kommersant.ru/rss/news.xml | regulatory | Yes |

### Наука

| Источник | URL | Тема | Strict |
|----------|-----|------|--------|
| arXiv | arxiv.org/rss/cs.ET | tech | No |

## 3. API-источники

| API | Назначение | Ключ |
|-----|------------|------|
| OpenAI | NL→SQL, генерация ответов | `OPENAI_API_KEY` |
| Exa | Поиск новостей | `EXA_API_KEY` |
| Firecrawl | Скрейпинг JS-страниц | `FIRECRAWL_API_KEY` |

## 4. Env-переменные

| Переменная | Описание | Дефолт |
|------------|----------|--------|
| `CORS_ORIGINS` | Разрешённые домены | `http://localhost:3000` |
| `OPENAI_API_KEY` | Ключ OpenAI | — |
| `EXA_API_KEY` | Ключ Exa | — |
| `FIRECRAWL_API_KEY` | Ключ Firecrawl | — |
| `LOGISTICS_COSTS` | Стоимость логистики (JSON) | — |

## См. также

- [[specs/data-pipeline]] — полный pipeline данных
- [[code/database]] — схема БД
- [[specs/digest-system]] — RSS-дайджест
