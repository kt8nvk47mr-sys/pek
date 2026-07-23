---
title: "Раунд 3: Безопасность и надёжность"
type: bug
created: 2026-07-20
updated: 2026-07-20
sources:
  - PLAN.md
tags: [security, reliability, audit, round3]
---

# Раунд 3: Безопасность и надёжность

Дата аудита: 2026-07-20. Всего исправлений: 43.

## Критичные — Безопасность (4)

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| R3-C1 | `run_query()` — нет LIMIT по умолчанию, LLM может сгенерировать `SELECT *` на миллионы строк | `DEFAULT_LIMIT = 100000` + автоматический LIMIT если нет в запросе | `data_service.py:62` |
| R3-C2 | Rate limiter — бесконечный рост `_chat_hits` dict (DoS) | `maxsize=10000` + aggressive cleanup каждые 60 сек | `main.py:40-73` |
| R3-C3 | Export без auth — mass data exfiltration | Rate limit на export (10 req/min/IP) | `export.py:29` |
| R3-C4 | Секреты `.env` заложены в git | `.gitignore` → `.env`, `.env.example` с плейсхолдерами | `.gitignore`, `.env.example` |

## Критичные — Надёжность (5)

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| R3-R1 | Нет global ErrorBoundary — Layout упадёт → белый экран | Обернуть Layout в ErrorBoundary | `App.tsx`, `main.tsx` |
| R3-R2 | `check_same_thread=False` без WAL mode | `PRAGMA journal_mode=WAL` при подключении | `db.py:10` |
| R3-R3 | Dashboard KPI `href` ведут на несуществующие роуты (404) | Убрать href или добавить роуты `/analytics`, `/quality` | `Dashboard.tsx:97-128` |
| R3-R4 | Budget деление на ноль — `total_fact / total_planned` | Guard: `total_planned ? ... : 0` | `Budget.tsx:103` |
| R3-R5 | NaN в JSON от `budget_service` — `NaN` propagation | `_clean()` на `planned_amount` перед делением | `budget_service.py:86` |

## Высокий приоритет — Backend (9)

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| R3-B1 | `validate_sql()` дублирует `_FORBIDDEN_SQL` — два механизма | Объединить: `validate_sql()` → единственный entry point | `data_service.py:56`, `ai_service.py:504` |
| R3-B2 | N+1 queries в `pricing_service.compare_formulas()` | Один запрос `WHERE contract_id IN (...)` | `pricing_service.py:499` |
| R3-B3 | N+1 queries в `pricing_router.get_formula()` — O(N) scan | `load_formulas(formula_id=...)` — SQL WHERE | `pricing.py:134` |
| R3-B4 | `alerts_service.get_all_alerts()` — 4 соединения на запрос | Один запрос с UNION ALL | `alerts_service.py:186` |
| R3-B5 | `CREATE TABLE IF NOT EXISTS` при каждом запросе alerts | Вызвать один раз при старте | `alerts_service.py:16` |
| R3-B6 | Hardcoded `USD/RUB = 85` в SQL backtest | Берётся из `exchange_rates` | `pricing.py:448` |
| R3-B7 | `_FORBIDDEN_SQL` не блокирует `ATTACH/DETACH/UNION` | Добавить в regex | `data_service.py:56` |
| R3-B8 | `contracts.py` — hardcoded column list без FK checks | `df.to_dict()` вместо `dict(zip(...))` | `contracts.py:48` |
| R3-B9 | Inconsistent pagination: quality — `limit/offset`, остальные — `page/page_size` | Привести к единому формату `page/page_size` | `quality.py` |

## Высокий приоритет — Frontend (6)

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| R3-F1 | `SortIcon` / `SidebarContent` — inline компоненты в render | Вынести из тела компонента | `Inventory.tsx`, `Logistics.tsx`, `Budget.tsx`, `Layout.tsx` |
| R3-F2 | `useDebounce` — таймер не очищается при unmount | `return () => clearTimeout(tickerRef.current)` | `useDebounce.ts:12` |
| R3-F3 | `Budget` / `WorldMap` — нет error state | Добавить `isError` + `ErrorState` | `Budget.tsx`, `WorldMap.tsx` |
| R3-F4 | `Chat` — quick questions не disabled при loading | `disabled={chatMutation.isPending}` | `Chat.tsx:114` |
| R3-F5 | `exportTable` — Object URL leak при ошибке blob | `try/finally { URL.revokeObjectURL }` | `exportTable.ts:23` |
| R3-F6 | `KPICard` loading detection через `value === '---'` | Убрать магическую строку | `KPICard.tsx:26` |

## Средний приоритет — a11y (4)

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| R3-A1 | Таблицы без `<caption>` или `aria-label` | Добавить `<caption>` | 6 компонентов с таблицами |
| R3-A2 | Кнопки сортировки без `aria-sort` | Добавить `aria-sort="ascending/descending"` | `Inventory.tsx`, `Logistics.tsx`, `Budget.tsx` |
| R3-A3 | `FormulaDetailDrawer` — нет `role="dialog"` + `aria-modal` | Добавить атрибуты | `FormulaDetailDrawer.tsx:33` |
| R3-A4 | `SearchInput` — нет label для screen reader | Добавить `aria-label` | `SearchInput.tsx:20` |

## Средний приоритет — Agent/Wiki (10)

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| R3-W1 | Orchestrator: `wiki/ADR/` uppercase → broken на Linux | Заменить на `wiki/adr/` | `orchestrator.md:8` |
| R3-W2 | Orchestrator: "16 агентов" — фактически 19 | Исправить число | `orchestrator.md:134` |
| R3-W3 | `data-pipeline.md`: несуществующая таблица `alert_states` + китайский текст | Удалить строку | `wiki/specs/data-pipeline.md:74` |
| R3-W4 | `index.md`: "12 таблиц" — фактически 17 | Исправить | `wiki/index.md:38` |
| R3-W5 | `data-pipeline.md`: устаревшая статистика строк | Уточнить что это семплы | `wiki/specs/data-pipeline.md:64-71` |
| R3-W6 | `gap-analyst.md`: "11 таблиц" — фактически 17 | Исправить | `gap-analyst.md:38` |
| R3-W7 | `risk-check.md`: "3 параллельных" vs 4 агента | Выровнять | `risk-check.md:75` |
| R3-W8 | `daily-briefing.md`: "6 агентов" vs 7 | Выровнять | `daily-briefing.md:26,70` |
| R3-W9 | `adr/001-stack-choice.md`: заголовок "vanilla JS", а внутри React | Исправить заголовок | `wiki/adr/001-stack-choice.md` |
| R3-W10 | `.env.example` не содержит `EXA_API_KEY`, `FIRECRAWL_API_KEY` | Добавить плейсхолдеры | `.env.example` |

## Низкий приоритет — Code quality (8)

| # | Проблема | Решение | Файлы |
|---|----------|---------|-------|
| R3-Q1 | Дублирование `handleSort` + `SortIcon` в 3 компонентах | Вынести в generic `useSortable` hook | `Inventory.tsx`, `Logistics.tsx`, `Budget.tsx` |
| R3-Q2 | `any` в `useChatMutation` return type (`unknown`) | Заменить на `ChatResponse` | `hooks/index.ts:166` |
| R3-Q3 | `digest.py` — `sys.path` mutation при импорте | Guard: `if _rss_path not in sys.path` (остаточная мутация) | `digest.py:8-10` |
| R3-Q4 | `forecast_service._monthly_avg` — `where` строка без валидации | Whitelist допустимых where-паттернов | `forecast_service.py:27` |
| R3-Q5 | `test-writer` vs `test-inzhener` — дублирование ответственности | Роли уже разделены: writer=создание из спек, inzhener=запуск/поддержка | `test-inzhener.md` |
| R3-Q6 | `data-inzhener.md`: несуществующая `data/templates/` | Удалена строка | `data-inzhener.md:38` |
| R3-Q7 | `log.md`: не обновлялся 2 дня | Добавлены записи за 2026-07-20 | `wiki/log.md` |
| R3-Q8 | Нет eslint/prettier в frontend | Добавлены lint/format/scripts в package.json | `package.json` |
