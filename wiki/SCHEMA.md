---
title: Wiki Schema
type: adr
created: 2026-07-16
updated: 2026-07-16
sources: []
tags: [wiki, schema, convention]
---

# Wiki Schema

## Структура каталогов

```
wiki/
├── SCHEMA.md          # этот файл — правила формата
├── index.md           # каталог всех страниц
├── log.md             # лог операций ingest/query/lint
├── adr/               # архитектурные решения (ADR-NNN)
├── domains/           # доменные модели (pitch, coke, procurement...)
├── code/              # обзоры кода (сгенерированы из AST)
├── bugs/              # баг-фикс доки
├── specs/             # спецификации фич
└── sources/           # указатели на исходники
```

## Типы страниц

| Тип | Каталог | Именование | Описание |
|-----|---------|------------|----------|
| `domain` | `domains/` | `kebab-case.md` | Доменная модель: сущности, связи, бизнес-правила |
| `code` | `code/` | `kebab-case.md` | Обзор модуля/сервиса, сгенерирован из AST |
| `adr` | `adr/` | `NNN-short-title.md` | Архитектурное решение (ADR-001, ADR-002...) |
| `bug` | `bugs/` | `YYYY-MM-DD-short-title.md` | Описание бага, root cause, фикс |
| `spec` | `specs/` | `kebab-case.md` | Спецификация фичи или подсистемы |

## YAML-фронтматтер

Каждая страница **обязана** иметь YAML-фронтматтер:

```yaml
---
title: Human-readable title
type: domain | code | adr | bug | spec
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources:
  - path/to/source.py
  - another/source.md
tags: [tag1, tag2, tag3]
---
```

Поля:
- **title** — читаемое название (обязательно)
- **type** — тип страницы из списка выше (обязательно)
- **created** — дата создания в ISO (обязательно)
- **updated** — дата последнего обновления (обязательно)
- **sources** — список исходников, из которых построена страница (пустой массив допустим)
- **tags** — теги для поиска и фильтрации

## Кросс-ссылки

Используй `[[wiki/page-name]]` формат (Obsidian-совместимый):

```markdown
См. [[domains/pitch]] для понимания сущности pitch.
Детали алгоритма в [[code/ai-service]].
Решение принято в [[adr/001-stack-choice]].
```

## Именование файлов

- Всё в `kebab-case.md`: `ai-service.md`, `001-stack-choice.md`, `2026-07-16-null-pointer-in-pitch.md`
- Без пробелов, без спецсимволов, без кириллицы в именах файлов
- ADR-и нумеруются трёхзначными цифрами: `001-`, `002-`, ...

## Формат index.md

```markdown
## Domain
- [[domains/pitch]] — сущность pitch, объём, качество
- [[domains/procurement]] — закупки, поставщики, контракты

## Code
- [[code/ai-service]] — NL→SQL движок
- [[code/pricing-service]] — расчёт цен

## ADR
- [[adr/001-stack-choice]] — выбор стека FastAPI + SQLite

## Bugs
(пока пусто)

## Specs
- [[specs/nl-to-sql]] — спецификация NL→SQL движка
```

## Формат log.md

```markdown
## [2026-07-16 14:30] ingest | domains/pitch.md | обновлён из backend/models.py
## [2026-07-16 15:00] lint | — | найдено 2 orphan-страницы
## [2026-07-16 15:05] query | "что такое pitch?" | ответ из domains/pitch.md
```

## Правила��作 (ingest / query / lint)

### Ingest
1. Прочитать исходник (файл, код, документ)
2. Определить тип страницы
3. Создать или обновить страницу с фронтматтером
4. Обновить кросс-ссылки на связанные страницы
5. Записать в log.md
6. Обновить index.md

### Query
1. Прочитать index.md для навигации
2. Найти релевантные страницы по тегам и содержимому
3. Синтезировать ответ из найденных страниц
4. Указать источники (ссылки на wiki-страницы)

### Lint
1. Проверить все страницы на наличие YAML-фронтматтера
2. Найти orphan-страницы (нет входящих ссылок)
3. Найти broken-ссылки (ссылка на несуществующую страницу)
4. Найти противоречия (разные страницы утверждают разное)
5. Записать результаты в log.md
