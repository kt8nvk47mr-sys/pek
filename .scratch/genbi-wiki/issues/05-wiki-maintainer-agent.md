# 05 — Wiki-maintainer: ingest + query + lint

**What to build:** Агент wiki-maintainer, который управляет wiki: ingest (чтение sources → создание/обновление страниц), query (NL-вопрос → ответ с цитатами из wiki), lint (поиск противоречий, сирот, дрифта).

**Blocked by:** 01 — Wiki: схема и структура каталогов, 02 — Wiki: начальный ingest доменных страниц

**Status:** ready-for-agent

- [ ] Создать `.claude/agents/wiki-maintainer.md` с секциями: role, tools, workflows, ingest protocol, query protocol, lint protocol
- [ ] Ingest protocol: принимает file path или glob → читает → создаёт/обновляет wiki-страницы → обновляет index.md → записывает в log.md
- [ ] Query protocol: принимает NL-вопрос → читает index.md → загружает релевантные страницы → синтезирует ответ с `[[ссылками]]` на источники
- [ ] Lint protocol: сканирует все страницы → находит противоречия (разные факты на разных страницах) → находит сироты (нет inbound-ссылок) → находит дрифт (устаревший контент) → отчёт в log.md
- [ ] Wiki-maintainer — единственный агент, который пишет в `wiki/`. Все остальные только читают.
