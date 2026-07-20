---
title: Система RSS-дайджеста
type: spec
created: 2026-07-20
updated: 2026-07-20
sources:
  - rss_digest/main.py
  - rss_digest/sources.py
  - rss_digest/classifier.py
  - rss_digest/scraper.py
  - rss_digest/formatter.py
  - rss_digest/sender.py
  - rss_digest/quotes.py
  - rss_digest/exa_search.py
  - rss_digest/firecrawl_client.py
tags: [дайджест, RSS, новости, парсинг, классификация]
---

# Система RSS-дайджеста

## Назначение

Автоматический сбор, классификация и рассылка новостей об алюминиевой отрасли для департамента обеспечения сырья.

## Архитектура

```
Источники (RSS/Scrape/Exa)
        │
        ▼
   ┌─────────┐
   │ Fetcher  │ ← Кеш ответов (FetchCache)
   └────┬────┘
        │
        ▼
   ┌────────────┐
   │ Classifier  │ ← Многоуровневая фильтрация
   └────┬───────┘
        │
        ▼
   ┌────────────┐
   │  Scraper   │ ← Playwright + Firecrawl fallback
   └────┬───────┘
        │
        ▼
   ┌────────────┐
   │  Quotes    │ ← Рыночные данные (LME, FX)
   └────┬───────┘
        │
        ▼
   ┌────────────┐
   │ Formatter  │ ← HTML-шаблон дайджеста
   └────┬───────┘
        │
        ▼
   ┌────────────┐
   │   Sender   │ ← Email SMTP
   └────────────┘
```

## Модули

| Модуль | Файл | Назначение |
|--------|------|------------|
| `main.py` | Точка входа | CLI, orchestration, конфигурация |
| `sources.py` | Реестр источников | RSS-каналы, темы, strict-режим |
| `fetcher.py` | Загрузчик | HTTP + RSS-парсинг + кеш |
| `classifier.py` | Классификатор | 5-уровневая фильтрация |
| `scraper.py` | Скрейпер | Playwright + Firecrawl |
| `exa_search.py` | Exa API | Поиск алюминиевых новостей |
| `firecrawl_client.py` | Firecrawl | Скрейпинг JS-страниц |
| `quotes.py` | Рыночные данные | LME, FX котировки |
| `formatter.py` | Форматер | HTML-шаблон дайджеста |
| `sender.py` | Отправитель | Email через SMTP |

## Источники (sources.py)

### Отраслевые (приоритет)
- MetalMiner — цены на металлы
- Light Metal Age — технологии
- Mining Technology — горнодобыча

### Commodities
- Investing.com — commodities RSS
- Bloomberg — markets

### Российские СМИ (strict=True)
- Interfax — экономика
- ТАСС — регуляторика
- Коммерсантъ — общие новости

### Наука
- arXiv — emerging tech

## Классификация (classifier.py)

### 5-уровневая фильтрация

1. **Blacklist** — автоматический отклон (стоп-слова)
2. **Strong keywords** — прямое попадание = принятие
3. **Weak keywords** — требуют compound-матча (контекстное слово)
4. **Regex patterns** — составные паттерны
5. **Scoring** — взвешенная оценка релевантности

### Категории (TOPIC_LABELS)

| Ключ | Метка |
|------|-------|
| `prices` | Цены и котировки |
| `competitors` | Конкуренты и отрасль |
| `regulatory` | Регуляторика и ESG |
| `tech` | Технологии |
| `macro` | Сырьё и энергетика |

### Strict-режим

Для общих СМИ (Коммерсантъ, ТАСС, Interfax) включается `strict=True`:
- Слабые ключевые слова требуют обязательного compound-матча
- Снижает количество ложных срабатываний

## Скрейпинг (scraper.py)

### Pipeline
1. RSS-парсинг (feedparser)
2. Playwright (JS-страницы)
3. Firecrawl fallback (когда Playwright недоступен)

### Кеш
- `FetchCache` — кеш HTTP-ответов
- Избегает повторных запросов к одним и тем же URL

## Формат (formatter.py)

HTML-дайджест с:
- Заголовком и датой
- Секциями по категориям (prices, competitors, regulatory, tech, macro)
- Рыночными данными (LME, FX)
- Ссылками на оригинальные статьи

## Конфигурация

Файл `config.yaml` в корне `rss_digest/`:
- `blacklist` — стоп-слова
- `strong_keywords` — сильные ключевые слова по категориям
- `weak_keywords` — слабые ключевые слова
- `compound_words` — контекстные слова для compound-матча
- SMTP-настройки для рассылки

## Запуск

```bash
# Ручной запуск
python -m rss_digest.main

# Dry-run (без отправки)
python -m rss_digest.main --dry-run

# Cron-режим
python -m rss_digest.main --cron
```

## Зависимости

- `feedparser` — RSS-парсинг
- `rapidfuzz` — нечёткое сравнение текстов
- `playwright` — скрейпинг JS-страниц
- `pyyaml` — конфигурация
- `requests` — HTTP

## См. также

- [[domains/procurement]] — контекст закупок
- [[domains/risks]] — мониторинг рисков через новости
