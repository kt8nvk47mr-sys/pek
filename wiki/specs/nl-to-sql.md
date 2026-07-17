---
title: "Спецификация: NL→SQL движок"
type: spec
created: 2026-07-16
updated: 2026-07-16
sources:
  - backend/services/ai_service.py
  - knowledge/SQL_PATTERNS.md
  - knowledge/TERMINOLOGY.md
tags: [nl2sql, openai, gpt, промпт, few-shot, безопасность, спецификация]
---

# Спецификация: NL→SQL движок

## Назначение

Превращает вопрос на естественном языке в SQL-запрос к БД `pitch_bi.db`. Возвращает SQL, данные и сформулированный ответ.

## Архитектура

```
Вопрос пользователя
    │
    ▼
build_messages() ─── SYSTEM_PROMPT (88 строк)
    │                + load_knowledge() (3 MD-файла)
    │                + get_schema_description() (текущая схема)
    │                + 15 few-shot из 30 доступных (question → SQL)
    │
    ▼
OpenAI GPT-4o (temperature=0.1, max_tokens=2000)
    │
    ▼
extract_sql() ─── regex: ```sql ... ``` или裸 SELECT
    │
    ▼
validate_sql() ─── блокирует DROP/DELETE/UPDATE/INSERT/ALTER/CREATE/TRUNCATE
    │
    ▼
run_query(sql) → DataFrame → list[dict]
    │
    ▼
ChatResponse { sql, answer, data, error }
```

## SYSTEM_PROMPT — структура промпта

88-строчный системный промпт содержит:

1. **Доменная модель** — цепочка "уголь → пек → анод → электролиз → алюминий"
2. **Формулы потребности** — пек = Al × 0.154, кокс = Al × 0.396 тонн на тонну Al
3. **Стандарты качества** — ТУ 14-1-53-95 для пека, ГОСТ для кокса, пороговые значения
4. **Описание всех 11 таблиц** с полным перечнем колонок и связями
5. **SQL-правила** (8 штук): фильтр по статусу, время, валюты, % брака, доля поставщика, потребность, остатки, единицы
6. **Multi-plant анализ** — БААЗ, СААЗ, БрАЗ
7. **Формат ответа** — 4 секции: вывод → SQL-блок → таблица → рекомендация

## Knowledge base

Загружается из `knowledge/` при каждом запросе:

| Файл | Содержание |
|------|-----------|
| `TERMINOLOGY.md` | Глоссарий: КУП, кокс, анод, ТУ, инкотермс |
| `QUALITY_STANDARDS.md` | Нормы качества ТУ и ГОСТ |
| `SQL_PATTERNS.md` | Типовые SQL-паттерны (321 строка) |

## Few-shot примеры

30 примеров вопрос→SQL в `FEW_SHOT_EXAMPLES`, из которых `build_messages()` отправляет первые 15. Покрывают:

- Базовые агрегации КУП, брак, тренды, контракты
- Сравнение с рынком, топ поставщиков, нарушения ТУ
- Нефтяной кокс (sponge/needle/fuel), качество кокса
- Inventory (остатки, safety stock, дней до исчерпания)
- Logistics (в пути, задержки, причины)
- Multi-plant (сравнение по заводам, потребность)
- Риски (HHI-индекс концентрации поставщиков)
- Формулы ценообразования (6 запросов)
- Экспортный паритет и нетбэки

## Безопасность

| Мера | Реализация |
|------|-----------|
| Только SELECT | `validate_sql()` блокирует все DML/DDL |
| Минимальная креативность | `temperature=0.1` |
| Лимит токенов | `max_tokens=2000` |
| Regex-extract | Парсит SQL из markdown-блоков или裸 SELECT |

### Блокируемые операции

```python
BLOCKED_KEYWORDS = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "CREATE", "TRUNCATE"]
```

## Ключевые функции

| Функция | Назначение |
|---------|-----------|
| `load_knowledge()` | Загрузка MD из knowledge/ |
| `extract_sql(response_text)` | Regex-извлечение SQL из ответа LLM |
| `validate_sql(sql)` | Базовая санитизация — только SELECT |
| `build_messages(question, schema, knowledge)` | Сборка messages[] для OpenAI API |
| `generate_answer(question, model)` | Полный цикл: вопрос → SQL → выполнение → ответ |

## Формат ответа

```
### Вывод
[Краткий ответ на вопрос]

### SQL
```sql
[Сгенерированный SQL]
```

### Данные
| col1 | col2 | col3 |
|------|------|------|
| ... | ... | ... |

### Рекомендация
[Действие, которое стоит предпринять]
```

## Связанные страницы

- [[code/ai-service]] — реализация в коде
- [[code/database]] — схема БД
- [[specs/sql-patterns]] — типовые SQL-паттерны
- [[code/backend-overview]] — общая архитектура
