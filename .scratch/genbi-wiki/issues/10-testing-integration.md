# 10 — Тестирование: оркестратор + wiki-maintainer + интеграция

**What to build:** Тесты для ключевых компонентов системы: routing оркестратора, ingest/query/lint wiki-maintainer, и интеграционный test end-to-end (вопрос → оркестратор → агент → ответ с wiki-контекстом).

**Blocked by:** 05 — Wiki-maintainer: ingest + query + lint, 06 — Orchestrator: маршрутизация + multi-agent синтез, 07 — Обновление 11 существующих агентов, 08 — Новые агенты

**Status:** ready-for-agent

- [ ] Тест оркестратора: given вопрос X → dispatches to agent Y (mock агентов)
- [ ] Тест оркестратора: multi-agent вопрос → parallel dispatch → synthesis
- [ ] Тест wiki-maintainer ingest: ingestion known source → expected page updates
- [ ] Тест wiki-maintainer lint: known contradictions/orphans detected
- [ ] Тест wiki-maintainer query: relevant pages found → synthesized answer
- [ ] Интеграционный test: question → orchestrator → agent → answer with wiki citations
- [ ] Убедиться что 62 существующих pricing-тестов по-прежнему проходят
- [ ] Каждый роутер: happy path + error case (существующие + новые)
