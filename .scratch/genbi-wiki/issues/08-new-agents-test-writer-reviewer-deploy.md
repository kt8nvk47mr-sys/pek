# 08 — Новые агенты: test-writer, code-reviewer, deploy-agent

**What to build:** Три новых агента, каждый со ссылками на wiki. test-writer генерирует тесты из wiki-спек, code-reviewer проверяет код против ADR, deploy-agent управляет сборкой и окружением.

**Blocked by:** 04 — Wiki: ADR-записи и feature-спеки, 05 — Wiki-maintainer: ingest + query + lint

**Status:** ready-for-agent

- [ ] Создать `.claude/agents/test-writer.md` — генерирует pytest-тесты на основе wiki/specs/* страниц. Отличается от test-inzhener: test-writer пишет новые тесты, test-inzhener запускает существующие.
- [ ] Создать `.claude/agents/code-reviewer.md` — проверяет код против wiki/adr/* и wiki/code/* стандартов. Проверяет: соответствие ADR, паттерны, именование, отступление от архитектуры.
- [ ] Создать `.claude/agents/deploy-agent.md` — сборка, настройка окружения, локальный деплой. Работает с start.bat/start.sh, requirements.txt, миграциями.
- [ ] Каждый агент: frontmatter с wiki_context, секция ## Wiki Context, role description, tools, workflows
