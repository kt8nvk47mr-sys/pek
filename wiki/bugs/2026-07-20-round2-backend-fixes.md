---
title: Раунд 2 — Backend исправления
type: bug
created: 2026-07-20
updated: 2026-07-20
sources:
  - PLAN.md
tags: [баг, backend, SQL-инъекция, connection-leak, rate-limiting]
---

# Раунд 2 — Backend исправления (2026-07-20)

## Краткое описание

Аудит агентской системой выявил 6 backend-багов и 9 backend-фич.

## Критические баги (B1-B6)

### B1: SQL-инъекция в get_price_trend()

**Проблема:** `months` интерполируется через f-string.
**Решение:** Параметризация через `?`.
**Файл:** `data_service.py:296`

### B2: Connection leak

**Проблема:** `conn.close()` без try/finally.
**Решение:** Обёртка в try/finally.
**Файл:** `data_service.py:48`

### B3: Memory leak в rate limiter

**Проблема:** IP не удаляются из `_chat_hits`.
**Решение:** Cleanup старых записей по TTL каждые 5 минут.
**Файл:** `main.py:31-46`

### B4: Rate limiter trailing slash

**Проблема:** Проверяет `/api/chat/` с trailing slash.
**Решение:** `rstrip('/')` перед сравнением.
**Файл:** `main.py:38`

### B5: validate_sql() отклоняет CTE

**Проблема:** `WITH ... AS` отклоняется как не-SELECT.
**Решение:** Разрешить WITH перед SELECT.
**Файл:** `ai_service.py:504`

### B6: Export без лимита строк

**Проблема:** OOM на больших таблицах.
**Решение:** `LIMIT 100000` в export queries.
**Файл:** `export.py`

## Backend фичи (B7-B15)

| # | Фича | Описание |
|---|------|----------|
| B7 | Health check | `GET /health` — DB + OpenAI |
| B8 | TTL-кеш | 60 сек для тяжёлых запросов |
| B9 | Chat streaming | SSE для LLM-ответов |
| B10 | CRUD alerts | acknowledge + dismiss |
| B11 | Contracts router | `GET /contracts` |
| B12 | KPI фильтры | date_from, date_to, plant |
| B13 | Quality pagination | offset, pass_tu, count |
| B14 | Structured logging | request ID, timing |
| B15 | Metrics endpoint | `/metrics` |

## Статистика

- **Backend багов:** 6/6 исправлено
- **Backend фич:** 9/9 реализовано
- **Файлов затронуто:** 6
