---
title: "ADR-003: Wiki по паттерну Karpathy LLM Wiki"
type: adr
created: 2026-07-16
updated: 2026-07-16
sources:
  - wiki/SCHEMA.md
  - knowledge/TERMINOLOGY.md
tags: [wiki, karpathy, llm-wiki, markdown, embeddings, выбор-паттерна]
---

# ADR-003: Wiki по паттерну Karpathy LLM Wiki

## Статус

Принято

## Контекст

Wiki нужна для:
- Хранения знаний о домене алюминиевого производства
- Навигации по архитектуре кода
- Отслеживания архитектурных решений (ADR)
- Спецификаций подсистем

Вопрос: использовать ли embedding search (RAG) или markdown-based wiki?

## Решение

Использовать **markdown-based wiki** по паттерну Karpathy LLM Wiki:
- Все страницы — Markdown с YAML-фронтматтером
- Навигация через `[[wiki/page-name]]` кросс-ссылки
- Индекс в `index.md`
- LLM читает файлы напрямую (без vector DB)

### Почему markdown + прямое чтение

| Критерий | Markdown wiki | RAG (embeddings) |
|----------|--------------|------------------|
| Инфраструктура | Файлы на диске | Vector DB (Qdrant, Pinecone) |
| Стоимость | $0 | $50-500/мес |
| Обновление | git commit | re-index pipeline |
| Поиск | grep + LLM | semantic search |
| Прозрачность | Видно что и где | Black box |
| Масштаб | 100-1000 страниц | 10K-1M документов |

**Ключевой фактор:** Наша wiki <100 страниц. LLM (GPT-4o) эффективно читает 50-100K токенов контекста. Весь `index.md` + релевантные страницы помещаются в context window.

### Паттерн Karpathy

```
wiki/
├── SCHEMA.md          # Правила формата
├── index.md           # Каталог всех страниц
├── log.md             # Лог операций
├── adr/               # Архитектурные решения
├── domains/           # Доменные модели
├── code/              # Обзоры кода
├── specs/             # Спецификации
└── bugs/              # Баг-фиксы
```

Каждая страница:
1. YAML-фронтматтер (title, type, created, sources, tags)
2. Markdown-тело с кросс-ссылками `[[path/name]]`
3. Связанные страницы в конце

### Механика поиска

```
Запрос пользователя
    │
    ▼
index.md → определить релевантные страницы
    │
    ▼
Read(rlevant_pages[]) → загрузить страницы
    │
    ▼
LLM → синтез ответа из загруженных страниц
```

## Альтернативы, которые отклонены

1. **RAG с embeddings** — избыточно для <100 страниц, дополнительные расходы
2. **Obsidian-only** — привязка к приложению, не работает из CLI
3. **Confluence/Notion** — external dependency, не работает offline

## Последствия

### Положительные

- $0 инфраструктурных расходов
- Полная прозрачность (git history)
- Работает offline
- LLM читает напрямую без посредников

### Отрицательные

- Semantic search ограничен (grep + keyword matching)
- При >500 страницах нужно будет добавить embeddings
- Ручная навигация через index.md

## Связанные страницы

- [[wiki/SCHEMA]] — правила формата wiki
- [[wiki/index]] — каталог страниц
