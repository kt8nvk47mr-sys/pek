# 04 — Wiki: ADR-записи и feature-спеки

**What to build:** Архитектурные решения (ADR) и спецификации подсистем в wiki. ADR фиксируют "почему" (стек, паттерны, ограничения), спеки — "что" (pricing engine, NL→SQL, оркестратор).

**Blocked by:** 01 — Wiki: схема и структура каталогов

**Status:** done

- [x] Создать `wiki/adr/001-stack-choice.md` — выбор FastAPI + SQLite + vanilla JS
- [x] Создать `wiki/adr/002-agent-architecture.md` — почему 16 агентов, а не один
- [x] Создать `wiki/adr/003-wiki-pattern.md` — почему LLM Wiki по Karpathy, а не embedding search
- [x] Создать `wiki/adr/004-single-developer.md` — почему git-backed, а не multi-user
- [x] Создать `wiki/specs/pricing-engine.md` — формулы fixed/floating/hybrid, sensitivity, backtesting
- [x] Создать `wiki/specs/nl-to-sql.md` — движок генерации SQL из NL, промпты, валидация
- [x] Создать `wiki/specs/orchestrator.md` — маршрутизация, multi-agent синтез, Actor tool
- [x] Обновить `wiki/index.md` — добавить ADR и спеки
- [x] Обновить `wiki/log.md` — записать операции
