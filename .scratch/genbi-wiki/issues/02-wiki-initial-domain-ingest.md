# 02 — Wiki: начальный ingest доменных страниц из knowledge/

**What to build:** 9 доменных wiki-страниц, созданных из существующих markdown-файлов в `knowledge/`. Каждая страница — это не копия, а реорганизованный контент с YAML-фронтматтером, кросс-ссылками `[[wiki/page]]` и one-liner в индексе. Индекс и лог обновлены.

**Blocked by:** 01 — Wiki: схема и структура каталогов

**Status:** ready-for-agent

- [ ] Ingest `knowledge/TERMINOLOGY.md` → `wiki/domains/terminology.md` (обзор терминологии)
- [ ] Ingest `knowledge/MATERIALS.md` → `wiki/domains/pitch.md`, `wiki/domains/coke.md`
- [ ] Ingest `knowledge/SUPPLIERS.md` → `wiki/domains/suppliers.md`
- [ ] Ingest `knowledge/QUALITY_STANDARDS.md` → `wiki/domains/quality.md`
- [ ] Ingest `knowledge/BUSINESS_PROCESSES.md` → `wiki/domains/procurement.md`, `wiki/domains/logistics.md`, `wiki/domains/pricing.md`, `wiki/domains/budget.md`
- [ ] Ingest `knowledge/RISKS.md` → `wiki/domains/risks.md`
- [ ] Ingest `knowledge/SQL_PATTERNS.md` → `wiki/specs/sql-patterns.md`
- [ ] Обновить `wiki/index.md` — добавить все созданные страницы
- [ ] Обновить `wiki/log.md` — записать каждую операцию ingest
- [ ] Каждая страница содержит кросс-ссылки `[[...]]` на связанные страницы
