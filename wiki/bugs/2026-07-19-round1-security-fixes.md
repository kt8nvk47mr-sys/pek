---
title: Раунд 1 — Исправления безопасности
type: bug
created: 2026-07-20
updated: 2026-07-20
sources:
  - PLAN.md
tags: [баг, безопасность, SQL-инъекция, CORS, rate-limiting]
---

# Раунд 1 — Исправления безопасности (2026-07-19)

## Краткое описание

Аудит безопасности выявил 9 критических уязвимостей, все исправлены за один день.

## Критические (C1-C9)

### C1: Захардкоженный год в Budget

**Проблема:** `useBudget(2025)` — год захардкожен.
**Решение:** `useBudget(new Date().getFullYear())`
**Файл:** `Budget.tsx:24`

### C2: SQL-инъекция в run_query()

**Проблема:** `run_query()` принимает произвольный SQL без валидации.
**Решение:** Whitelist SELECT + запрет DDL/DML через regex.
**Файл:** `data_service.py`

### C2b: f-string инъекции

**Проблема:** `get_quality`, `get_petroleum_coke` используют f-string для SQL.
**Решение:** Параметризация через `?`.
**Файл:** `data_service.py`

### C3: CORS `*`

**Проблема:** Доступ с любого домена.
**Решение:** `CORS_ORIGINS` env variable.
**Файл:** `main.py`, `.env.example`

### C4: Нет тестов

**Проблема:** Только pricing-тесты.
**Решение:** Тесты для data_service, ai_service, alerts_service.
**Файл:** `backend/tests/`

### C5: SQL-инъекция через перенос строки

**Проблема:** `DROP` обходится переносом строки в regex.
**Решение:** `re.search(r'\b(DROP|DELETE|...)\b', sql_upper)` с флагом IGNORECASE.
**Файл:** `data_service.py`

### C6: SQL-инъекция в forecast_service

**Проблема:** f-string для table/date_col/price_col.
**Решение:** Whitelist допустимых таблиц/колонок.
**Файл:** `forecast_service.py`

### C7: SQL-инъекция в budget_service

**Проблема:** year интерполируется через f-string.
**Решение:** Параметризация через `?`.
**Файл:** `budget_service.py`

### C8: Нет ограничения размера файла

**Проблема:** `upload-formula` принимает файл без ограничения.
**Решение:** `max_size=1MB`.
**Файл:** `pricing.py`

### C9: Нет max_length для вопроса

**Проблема:** `ChatRequest.question` без `max_length` — мегабайт текста в OpenAI.
**Решение:** `max_length=4000`.
**Файл:** `models.py`

## Статистика

- **Всего критических:** 9
- **Исправлено:** 9/9
- **Время:** 1 день
- **Файлов затронуто:** 8
