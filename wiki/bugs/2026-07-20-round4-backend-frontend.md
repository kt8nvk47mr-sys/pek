---
title: "Раунд 4: Backend и Frontend"
type: bug
created: 2026-07-20
updated: 2026-07-20
sources:
  - PLAN.md
tags: [backend, frontend, audit, round4]
---

# Раунд 4: Backend и Frontend

Дата аудита: 2026-07-20. Всего исправлений: 17.

## Высокий приоритет — Backend (5)

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| R4-B1 | Few-shot примеры в `ai_service.py` содержат hardcoded `* 85` FX rate — LLM может усвоить 85 вместо запроса курса из `market_prices` | Заменить `* 85` на подзапрос или комментарий в few-shot | `ai_service.py:424,481` |
| R4-B2 | `budget_service.py` — default `year=2025` захардкожен в сигнатуре функции | `year: int = datetime.now().year` | `budget_service.py:11,143` |
| R4-B3 | `main.py:74` — дублирующийся `from fastapi.responses import JSONResponse` внутри функции (уже импортирован на уровне модуля) | Удалить внутренний импорт | `main.py:74` |
| R4-B4 | `data_service.py:81` — `import logging` внутри блока except. Должен быть на уровне модуля | Вынести `import logging` наверх | `data_service.py:81` |
| R4-B5 | `routers/chat.py:62` — `df.to_dict(orient="records")` без лимита строк в streaming endpoint. 100K строк в JSON — большие затраты памяти | Добавить `MAX_STREAM_ROWS = 10000` + limit | `routers/chat.py:62` |

## Средний приоритет — Backend (5)

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| R4-B6 | `routers/chat.py:73` — `str(e)` в SSE error response утекает внутренние детали ошибки клиенту | Маскировать: `{"type": "error", "message": "Внутренняя ошибка сервера"}` | `routers/chat.py:73` |
| R4-B7 | `pricing_service.py:477` — `calculate_price()` вызывается N раз в цикле backtest, но для fixed формул результат одинаковый каждый месяц | Кешировать результат для fixed формул | `pricing_service.py:477` |
| R4-B8 | `cache.py` — нет лимита на размер `_cache` dict. При большом количестве уникальных вызовов — бесконечный рост памяти | `MAX_CACHE_SIZE = 1000` + evict oldest | `cache.py:6` |
| R4-B9 | `alerts_service.py:16` — `_alert_states_initialized` не thread-safe (race condition при параллельных запросах) | Использовать `threading.Lock` | `alerts_service.py:16` |
| R4-B10 | `ai_service.py:523` — используется только 15 из ~25 few-shot примеров. Остальные 10 отбрасываются | Увеличить лимит до 20 или использовать все | `ai_service.py:523` |

## Низкий приоритет — Backend (2)

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| R4-B11 | `data_service.py:57` — `_FORBIDDEN_SQL` включает `UNION` — может блокировать легитимные CTE с UNION | Убрать `UNION` из regex (UNION сам по себе не опасен) | `data_service.py:57` |
| R4-B12 | `pricing_service.py:572` — `analyze_volume_discounts` не учитывает индексацию в расчёте эффективной цены | Добавить параметр `market_indices` | `pricing_service.py:539` |

## Высокий приоритет — Frontend (3)

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| R4-F1 | `Layout.tsx:50` — `SidebarContent` всё ещё определён внутри компонента (пересоздаётся при каждом рендере) | Вынести за тело компонента | `Layout.tsx:50` |
| R4-F2 | `Digest.tsx` — нет error state для `newsError` | Добавить `ErrorState` при ошибке | `Digest.tsx:50` |
| R4-F3 | `AlertsPanel.tsx:49` — dropdown `w-[400px]` может выйти за viewport на маленьких экранах | Проверить `max-w-[calc(100vw-2rem)]` (уже есть ✓) | `AlertsPanel.tsx:49` |

## Средний приоритет — Frontend (2)

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| R4-F4 | `Pricing.tsx` — табы не имеют `role="tablist"` / `role="tab"` / `aria-selected` | Добавить ARIA атрибуты для табов | `Pricing.tsx:36-57` |
| R4-F5 | `Dashboard.tsx` — heatmap таблица не имеет `<caption>` | Добавить `<caption className="sr-only">` | `Dashboard.tsx:279` |
