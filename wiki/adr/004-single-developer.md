---
title: "ADR-004: Git-backed wiki для одного разработчика"
type: adr
created: 2026-07-16
updated: 2026-07-16
sources:
  - wiki/SCHEMA.md
  - .gitignore
tags: [wiki, git, single-developer, versioning, backup]
---

# ADR-004: Git-backed wiki для одного разработчика

## Статус

Принято

## Контекст

Wiki должна:
- Хранить знания о домене и коде
- Быть версионируемой (git history)
- Быть доступной из CLI и IDE
- Поддерживать backup

Вопрос: multi-user wiki с аутентификацией или git-backed для одного разработчика?

## Решение

**Git-backed wiki** для одного разработчика:
- Все файлы в `.md` в git-репозитории
- Нет аутентификации или multi-user доступа
- Backup через git push
- Версионирование через git history

### Почему git-backed

| Критерий | Git-backed | Multi-user wiki |
|----------|-----------|----------------|
| Аутентификация | Не нужна | Обязательна |
| Конфликты | Нет (1 человек) | Нужен merge/lock |
| Версионирование | git log | Ручное |
| Backup | git push | Ручной |
| Доступ | CLI/IDE/API | Browser-only |
| Стоимость | $0 | $50-500/мес |

**Ключевой фактор:** Один разработчик, внутренний инструмент. Multi-user аутентификация — overengineering.

### Паттерн использования

```
# 1. Изменить wiki
vim wiki/domains/pricing.md

# 2. Записать в log
echo "## [$(date +%Y-%m-%d\ %H:%M)] update | domains/pricing.md | обновлены формулы" >> wiki/log.md

# 3. Commit
git add wiki/ && git commit -m "update pricing domain"

# 4. Push (backup)
git push
```

### Интеграция с AI-агентами

Агенты могут:
- Читать wiki через `Read` tool
- Обновлять wiki через `Edit` tool
- Логировать операции в `log.md`
- Обновлять `index.md`

Нет race conditions — один агент работает за раз.

## Альтернативы, которые отклонены

1. **Notion/Confluence** — external dependency, не работает offline
2. **Obsidian Sync** — $4/мес, избыточно
3. **Multi-user wiki с LDAP** — overengineering для 1 разработчика
4. **SQLite-backed wiki** — нет преимуществ перед markdown

## Последствия

### Положительные

- Полная история изменений (git log)
- Backup через git push
- Доступ из любой IDE/CLI
- Интеграция с AI-агентами (Read/Edit tools)

### Отрицательные

- Нет multi-user (не критично)
- Нет web UI для навигации (решается через index.md)
- Conflict resolution не нужен (1 человек)

## Связанные страницы

- [[wiki/SCHEMA]] — правила формата
- [[wiki/index]] — каталог страниц
