---
title: Wiki Log
type: spec
created: 2026-07-16
updated: 2026-07-17
sources: []
tags: [wiki, log]
---

# Wiki Log

Append-only лог всех wiki-операций. Формат:

```
## [YYYY-MM-DD HH:MM] operation | target | details
```

Операции: `ingest`, `query`, `lint`, `create`, `update`

---

## [2026-07-16 00:00] ingest | domains/terminology.md | из knowledge/TERMINOLOGY.md — глоссарий терминов
## [2026-07-16 00:00] ingest | domains/pitch.md | из knowledge/MATERIALS.md — каменноугольный пек (КУП)
## [2026-07-16 00:00] ingest | domains/coke.md | из knowledge/MATERIALS.md — нефтяной кокс
## [2026-07-16 00:00] ingest | domains/suppliers.md | из knowledge/SUPPLIERS.md — обзор рынка поставщиков
## [2026-07-16 00:00] ingest | domains/quality.md | из knowledge/QUALITY_STANDARDS.md — стандарты качества
## [2026-07-16 00:00] ingest | domains/procurement.md | из knowledge/BUSINESS_PROCESSES.md — закупки
## [2026-07-16 00:00] ingest | domains/logistics.md | из knowledge/BUSINESS_PROCESSES.md + knowledge/SUPPLIERS.md — логистика
## [2026-07-16 00:00] ingest | domains/pricing.md | из knowledge/BUSINESS_PROCESSES.md + knowledge/MATERIALS.md — ценообразование
## [2026-07-16 00:00] ingest | domains/budget.md | из knowledge/BUSINESS_PROCESSES.md — бюджет
## [2026-07-16 00:00] ingest | domains/risks.md | из knowledge/RISKS.md — риски и compliance
## [2026-07-16 00:00] ingest | specs/sql-patterns.md | из knowledge/SQL_PATTERNS.md — SQL-паттерны
## [2026-07-16 00:00] update | index.md | добавлены все 11 ingest-страниц
## [2026-07-16 12:00] ingest | code/backend-overview.md | из graphify-out/ + backend/main.py — архитектура бэкенда
## [2026-07-16 12:00] ingest | code/ai-service.md | из backend/services/ai_service.py — NL→SQL движок
## [2026-07-16 12:00] ingest | code/pricing-engine.md | из backend/services/pricing_service.py + tests — формулы и расчёты
## [2026-07-16 12:00] ingest | code/routers.md | из backend/routers/ — обзор 14 роутеров
## [2026-07-16 12:00] ingest | code/frontend-overview.md | из frontend/src/ — структура SPA
## [2026-07-16 12:00] ingest | code/database.md | из backend/services/data_service.py — схема 13 таблиц
## [2026-07-16 12:00] update | index.md | добавлены 6 code-страниц
## [2026-07-16 00:00] create | code/backend-overview.md | обзор бэкенда из AST-графа
## [2026-07-16 00:00] create | code/ai-service.md | NL→SQL движок из AST-графа
## [2026-07-16 00:00] create | code/pricing-engine.md | pricing engine из AST-графа
## [2026-07-16 00:00] create | code/routers.md | обзор 14 роутеров из AST-графа
## [2026-07-16 00:00] create | code/frontend-overview.md | структура фронтенда из AST-графа
## [2026-07-16 00:00] create | code/database.md | схема БД из AST-графа
## [2026-07-16 00:00] update | index.md | добавлены 6 кодовых страниц в раздел Code
## [2026-07-16 13:00] update | code/pricing-engine.md | исправлено количество тестов: ~45 → 62
## [2026-07-16 13:00] update | code/database.md | исправлено количество таблиц: 13 → 12, удалена битая ссылка [[code/data-service]]
## [2026-07-16 13:00] update | index.md | исправлены описания: 45→62 тестов, 13→12 таблиц
## [2026-07-16 14:00] update | code/ai-service.md | few-shot: 24→30 примеров (15 отправляется), SYSTEM_PROMPT 98→88 строк
## [2026-07-16 14:00] update | code/pricing-engine.md | dataclasses: исправлены поля PricingFormula, PriceCalculation, SensitivityResult
## [2026-07-16 14:00] update | code/database.md | добавлены колонки: production_plan+notes, contracts+4, inventory+notes, logistics+2, contract_pricing_formulas+8, petroleum_coke+7
## [2026-07-16 14:00] update | code/frontend-overview.md | типы: 30+→25 в types + 5 в client, API: добавлены 10 функций
## [2026-07-16 15:00] create | adr/001-stack-choice.md | ADR: выбор стека FastAPI + SQLite + vanilla JS
## [2026-07-16 15:00] create | adr/002-agent-architecture.md | ADR: архитектура из 16 специализированных агентов
## [2026-07-16 15:00] create | adr/003-wiki-pattern.md | ADR: wiki по паттерну Karpathy LLM Wiki
## [2026-07-16 15:00] create | adr/004-single-developer.md | ADR: git-backed wiki для одного разработчика
## [2026-07-16 15:00] create | specs/pricing-engine.md | спецификация pricing engine: формулы, sensitivity, backtest
## [2026-07-16 15:00] create | specs/nl-to-sql.md | спецификация NL→SQL движка: промпт, few-shot, безопасность
## [2026-07-16 15:00] create | specs/orchestrator.md | спецификация оркестратора: маршрутизация, multi-agent синтез
## [2026-07-16 15:00] update | index.md | добавлены 4 ADR и 3 спеки в каталог
