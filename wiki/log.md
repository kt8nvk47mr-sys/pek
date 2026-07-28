---
title: Wiki Log
type: spec
created: 2026-07-16
updated: 2026-07-24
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
## [2026-07-18 00:00] update | ALL_BUSINESS_QUESTIONS.md + QUESTION_DATA_MAPPING.md | обновлены статусы F1-F12 с ✗ на ✓ (данные contract_pricing_formulas есть в БД: 6 записей). Покрытие MVP: 56% → 74%. Пробелы: A6 (LME), Q3 (production_log), S1/A5 (2+ года истории цен)
## [2026-07-18 00:00] create | specs/lme-prices-spec.md | спецификация витрины LME Prices: структура таблицы, семпл 55 записей, SQL-паттерны для корреляции и индексации
## [2026-07-18 00:00] update | DATA_SPEC.md | добавлена §12 lme_prices (11 полей) + связи с market_prices и contract_pricing_formulas
## [2026-07-18 00:00] create | specs/production-log-spec.md | спецификация витрины Production Log: структура 18 полей, семпл 23 инцидента, SQL-паттерны для корреляции зольность vs инциденты
## [2026-07-18 00:00] update | DATA_SPEC.md | добавлена §13 production_log (18 полей) + связи с quality, production_plan, suppliers. Покрытие MVP: 74% → 74% (Q3: ✗ → ⚠)
## [2026-07-18 00:00] update | DATA_SPEC.md | добавлен §11 petroleum_coke (14 полей), обновлена таблица приоритетов (14 датасетов), обновлена классификация MVP/Post-MVP/Витрины
## [2026-07-18 00:00] update | gap-analyst.md | обновлена таблица агентов: 14 таблиц (добавлены lme_prices, production_log, global_trade_flows)
## [2026-07-18 00:00] summary | Полная спецификация данных: 14 таблиц, 13 семплов CSV, 2 спеки витрин (lme_prices, production_log) для IT-отдела. Покрытие: 49/66 (74%) ✓, 16/66 (24%) ⚠, 1/66 (2%) ✗
## [2026-07-18 00:00] create | pitch_bi.db | Полная SQLite база: 14 таблиц, 22 индекса, 697 строк. Создана скриптом scripts/create_full_db.py
## [2026-07-18 00:00] create | specs/data-model.md | ER-диаграмма Mermaid: все 14 таблиц, связи, статистика. Схема для документации и IT-отдела
## [2026-07-18 00:00] update | suppliers.csv | Расширение справочника поставщиков: 7 → 12 записей (добавлены ExxonMobil, JFE Chemical, GrafTech, Rosneft, Лукойл). Полный цикл: DATA_SPEC.md, database.md, gap-analyst, create_full_db.py, data-model.md
## [2026-07-18 00:00] create | global_trade_flows.csv | Создан семпл: 17 записей (торговые потоки алюминия, глинозёма, бокситов). Добавлена §14 в DATA_SPEC.md, обновлён data-model.md
## [2026-07-18 00:00] create | exchange_rates.csv | Создан семпл: 46 записей (курсы USD/RUB, EUR/RUB, USD/CNY за 2024-2025). Добавлена §15 в DATA_SPEC.md
## [2026-07-18 00:00] create | baaninfo_prices.csv | Создан семпл: 30 записей (котировки пека и кокса BaanInfo за 2024-2025). Добавлена §16 в DATA_SPEC.md
## [2026-07-18 00:00] create | argus_prices.csv | Создан семпл: 26 записей (котировки пека, кокса, глинозёма Argus Media за 2024-2025). Добавлена §17 в DATA_SPEC.md
## [2026-07-18 00:00] summary | Полная модель данных: 17 таблиц, 17 семплов CSV, 821 строка. Классификация: 6 MVP + 5 Post-MVP + 3 внешних + 2 витрины + 1 торговые потоки
## [2026-07-20 00:00] update | adr/001-stack-choice.md | Исправлен заголовок: "vanilla JS" → "React" (соответствует кодовой базе)
## [2026-07-20 00:00] update | index.md | Исправлено количество таблиц: 12 → 17
## [2026-07-20 00:00] update | specs/data-pipeline.md | Удалена несуществующая таблица alert_states с китайским текстом, добавлено примечание о семплах
## [2026-07-20 00:00] update | gap-analyst.md | Исправлено количество таблиц: 11 → 17
## [2026-07-20 18:00] update | orchestrator.md, gap-analyst.md, index.md, daily-briefing.md | Раунд 3 аудита: исправлены case wiki/ADR→adr, количества таблиц 12→17 и агентов 16→19/7
## [2026-07-20 18:00] update | data-pipeline.md | Удалена несуществующая таблица alert_states, добавлено примечание о семпл-данных
## [2026-07-20 18:00] update | adr/001-stack-choice.md | Исправлен заголовок: "vanilla JS" → "React"
## [2026-07-20 18:00] update | risk-check.md, daily-briefing.md | Сверены количества агентов с routing table
## [2026-07-20 19:00] ingest | knowledge/ALUMINUM_PRODUCTION.md | Создан полный обзор цикла производства алюминия (бокситы → глинозём → электролиз → переработка → рецикл). Обновлён TERMINOLOGY.md (новые термины: боксит, Байер, Холл-Эру, криолит, красный шлам и др.)
## [2026-07-20 19:00] create | domains/aluminum-production.md | Wiki-страница: полный цикл производства алюминия с кросс-ссылками на quality, suppliers, procurement, pricing, risks
## [2026-07-20 20:00] create | bugs/2026-07-20-round3-security-reliability.md | Раунд 3: 43 исправления безопасности и надёжности
## [2026-07-20 20:00] create | bugs/2026-07-20-round4-backend-frontend.md | Раунд 4: 17 исправлений backend и frontend
## [2026-07-20 20:00] create | sources/index.md | Каталог источников данных: 17 таблиц, 18 CSV, 6 внешних API
## [2026-07-20 20:00] update | index.md | Добавлены bug-страницы Раундов 3-4 и обновлён раздел Sources
## [2026-07-20 20:30] update | code/routers.md | Исправлено количество роутеров: 14 → 15 (добавлен contracts), эндпоинтов: 35 → 37
## [2026-07-20 20:30] update | code/backend-overview.md | Исправлено CORS: "*" → configurable, количество роутеров: 14 → 15
## [2026-07-20 20:30] update | code/frontend-overview.md | Обновлена структура файлов: добавлены pages/, features/, hooks/, lib/, исправлено описание хуков
## [2026-07-20 21:00] create | specs/websocket.md | Спецификация WebSocket: real-time уведомления, KPI, алерты, логистика
## [2026-07-20 21:00] create | specs/e2e-testing.md | Спецификация E2E тестирования: Playwright, критичные сценарии, CI/CD
## [2026-07-20 21:00] create | specs/docker-deployment.md | Спецификация Docker: docker-compose, Makefile, среды
## [2026-07-20 21:00] create | specs/authentication.md | Спецификация аутентификации: JWT, роли, защита эндпоинтов
## [2026-07-20 21:00] update | index.md | Добавлены 4 новых spec-страницы: websocket, e2e, docker, auth
## [2026-07-20 21:30] update | .claude/agents/wiki-maintainer.md | Исправлен путь wiki/ADR/ → wiki/adr/ (case sensitivity)
## [2026-07-23 23:00] create | data tables | Новые таблицы материалов: bauxite, alumina, anodes, oil_products, coal, gas, energy, caustic_soda, cryolite, ligature, flux, refractory (12 таблиц, 140+ записей)
## [2026-07-23 23:00] update | existing tables | Расширение существующих таблиц полем material_category и multi-material полями
## [2026-07-23 23:00] create | AI few-shot | 15 новых few-shot примеров для таблиц материалов
## [2026-07-23 23:00] create | UI | Role selector (4 бизнес-роли), MaterialSidebar (13 категорий), дашборды: zakupshchik, analitik, rukovoditel, director
## [2026-07-24 00:00] create | backend | Alerter engine (5 правил), email-сервис, role-based export (Excel/PDF), email digest
## [2026-07-24 00:00] create | UI | PWA manifest, service worker, responsive layout
## [2026-07-24 00:00] create | integrations | 1C ERP adapter, MES/SCADA adapter, report scheduler (daily/weekly/quarterly)
## [2026-07-24 00:00] create | .claude/agents/ | Новые агенты: energik, technolog, strateg-zakupok
## [2026-07-24 00:00] create | digital twin | 7 таблиц: opponents, negotiations, audio, transcripts, profiles, strategies, simulations + семплы CSV
## [2026-07-24 00:00] create | negotiations | CRUD оппонентов, список переговоров, загрузка аудио, Whisper-транскрипция, NLP-анализ, профили оппонентов, виртуальный тренинг, стратегические рекомендации
## [2026-07-24 00:00] create | wiki/domains/digital-twin.md | Доменная модель цифрового двойника: оппоненты, переговоры, тренировки, геймификация
## [2026-07-24 00:00] update | wiki/index.md | Добавлена ссылка на digital-twin
## [2026-07-24 21:00] create | digital-twin-frontend | Training history, gamification (progress/achievements/leaderboard), TTS-voice, extended dossier UI
