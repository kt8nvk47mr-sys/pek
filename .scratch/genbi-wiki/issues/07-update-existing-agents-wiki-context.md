# 07 — Обновление 11 существующих агентов (wiki_context)

**What to build:** Все 11 существующих агентов получают: (1) обновлённый frontmatter с полем `wiki_context` (список wiki-страниц), (2) новую секцию "## Wiki Context" с перечнем страниц для чтения. Границы агентов не меняются — каждый по-прежнему работает только со своими таблицами/файлами.

**Blocked by:** 02 — Wiki: начальный ingest доменных страниц, 03 — Wiki: кодовые обзоры из graphify, 04 — Wiki: ADR-записи и feature-спеки

**Status:** done

- [x] Обновить `analitik-zakupok.md` — wiki_context: domains/procurement, domains/suppliers, specs/sql-patterns
- [x] Обновить `cenovik.md` — wiki_context: domains/pricing, specs/pricing-engine, adr/001-stack-choice
- [x] Обновить `logist.md` — wiki_context: domains/logistics
- [x] Обновить `spec-po-kachestvu.md` — wiki_context: domains/quality
- [x] Обновить `budgetnik.md` — wiki_context: domains/budget
- [x] Обновить `planovschik.md` — wiki_context: domains/procurement, domains/pitch, domains/coke
- [x] Обновить `risk-analitik.md` — wiki_context: domains/risks, domains/suppliers
- [x] Обновить `data-inzhener.md` — wiki_context: code/database, specs/sql-patterns
- [x] Обновить `test-inzhener.md` — wiki_context: specs/pricing-engine, specs/nl-to-sql
- [x] Обновить `backend-dev.md` — wiki_context: code/backend-overview, code/ai-service, adr/*
- [x] Обновить `frontend-dev.md` — wiki_context: code/frontend-overview
- [x] Каждый агент: frontmatter `wiki_context: [список страниц]` + секция `## Wiki Context` с описанием что читать и зачем
