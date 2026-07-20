# 01 — Wiki: схема и структура каталогов

**What to build:** Полная структура wiki-директории с файлом-схемой, индексом и логом. Wiki работает как git-tracked markdown с YAML-фронтматтером и `[[wikilink]]` кросс-ссылками. Совместима с Obsidian graph view.

**Blocked by:** None — can start immediately.

**Status:** done

- [x] Создать `wiki/SCHEMA.md` с описанием форматов страниц, именования (`kebab-case.md`), типов страниц (`domain`, `code`, `adr`, `bug`, `spec`), правил ingest/query/lint
- [x] Создать `wiki/index.md` — пустой каталог с шаблоном формата: категория → ссылка → one-liner → метаданные
- [x] Создать `wiki/log.md` — пустой лог с форматом `## [YYYY-MM-DD HH:MM] operation | target | details`
- [x] Создать поддиректории: `wiki/adr/`, `wiki/domains/`, `wiki/code/`, `wiki/bugs/`, `wiki/specs/`, `wiki/sources/`
- [x] Каждая страница имеет YAML-фронтматтер: title, type, created, updated, sources, tags
