---
title: Wiki Index
type: spec
created: 2026-07-16
updated: 2026-07-17
sources: []
tags: [wiki, index]
---

# Wiki Index

Каталог всех wiki-страниц. Обновляется при каждой ingest-операции.

## Domain

| Страница | Описание |
|----------|----------|
| [[domains/terminology]] | Глоссарий терминов департамента обеспечения сырья |
| [[domains/pitch]] | Каменноугольный пек (КУП): свойства, рынок, производители |
| [[domains/coke]] | Нефтяной кокс: типы, свойства, рынок |
| [[domains/suppliers]] | Поставщики пека и кокса: рейтинг, стратегии, риски |
| [[domains/quality]] | Стандарты качества: ТУ, ГОСТ, контроль, рекламации |
| [[domains/procurement]] | Закупки: стратегическое, тактическое, операционное управление |
| [[domains/logistics]] | Логистика: маршруты, транспорт, safety stock |
| [[domains/pricing]] | Ценообразование: сезонность, экспортный паритет, нетбэк |
| [[domains/budget]] | Бюджет: расчёт потребности, KPI, стратегии управления ценами |
| [[domains/risks]] | Риски и compliance: классификация, митигация, инцидент-менеджмент |

## Code

| Страница | Описание |
|----------|----------|
| [[code/backend-overview]] | Backend: FastAPI, SQLite, сервисы, архитектура |
| [[code/ai-service]] | NL→SQL движок: промпт, few-shot, безопасность |
| [[code/pricing-engine]] | Формулы ценообразования, расчёты, 62 теста |
| [[code/routers]] | Обзор 14 роутеров и ~35 эндпоинтов |
| [[code/frontend-overview]] | React SPA: компоненты, маршруты, API-клиент |
| [[code/database]] | Схема SQLite: 12 таблиц, связи, колонки |

## ADR

| Страница | Описание |
|----------|----------|
| [[adr/001-stack-choice]] | Выбор стека FastAPI + SQLite + vanilla JS |
| [[adr/002-agent-architecture]] | Почему 16 специализированных агентов |
| [[adr/003-wiki-pattern]] | Wiki по паттерну Karpathy LLM Wiki |
| [[adr/004-single-developer]] | Git-backed wiki для одного разработчика |

## Bugs

| Страница | Описание |
|----------|----------|

## Specs

| Страница | Описание |
|----------|----------|
| [[specs/sql-patterns]] | Типовые SQL-паттерны для аналитики закупок |
| [[specs/pricing-engine]] | Формулы fixed/floating/hybrid, sensitivity, backtest |
| [[specs/nl-to-sql]] | Движок генерации SQL из NL, промпты, валидация |
| [[specs/orchestrator]] | Маршрутизация, multi-agent синтез, Actor tool |
