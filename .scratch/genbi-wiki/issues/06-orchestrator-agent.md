# 06 — Orchestrator: маршрутизация + multi-agent синтез

**What to build:** Агент-оркестратор, который принимает NL-вопрос пользователя, определяет какого(их) агента(ов) вызвать, диспатчит через Actor tool, синтезирует ответ с цитатами из wiki. Поддержка multi-agent вопросов (например, "общая стоимость включая логистику и штрафы за качество").

**Blocked by:** 05 — Wiki-maintainer: ingest + query + lint

**Status:** ready-for-agent

- [ ] Создать `.claude/agents/orchestrator.md` с секциями: role, routing table, dispatch protocol, synthesis protocol
- [ ] Routing table:映射 доменных вопросов → агенты (analitik-zakupok, cenovik, logist, spec-po-kachestvu, budgetnik, planovschik, risk-analitik, data-inzhener, test-inzhener, backend-dev, frontend-dev, wiki-maintainer)
- [ ] Dispatch protocol: для single-agent вопроса → один Actor call; для multi-agent → parallel Actor calls
- [ ] Synthesis protocol: собрать ответы от агентов → объединить → добавить wiki-цитаты → вернуть пользователю
- [ ] Multi-agent пример: "сколько стоит доставка с учётом брака?" → cenovik + logist + spec-po-kachestvu parallel → synthesis
- [ ] Orchestrator НЕ отвечает сам — только маршрутизирует и синтезирует
