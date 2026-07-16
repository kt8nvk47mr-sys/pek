---
title: Database — схема БД
type: code
created: 2026-07-16
updated: 2026-07-16
sources:
  - backend/services/data_service.py
  - backend/services/db.py
tags: [database, sqlite, схема, таблицы, миграции]
---

# Database — схема БД

## Подключение

`backend/services/db.py`:
- Файл: `pitch_bi.db` (относительно корня проекта)
- Драйвер: `sqlite3` с `check_same_thread=False`
- Функция: `get_connection() → sqlite3.Connection`

ORM нет — все запросы через прямой SQL + pandas DataFrame.

## Таблицы (13)

### `purchases` — Закупки КУП (60 rows)

| Колонка | Тип | Описание |
|---------|-----|----------|
| purchase_id | TEXT PK | ID закупки |
| date | TEXT | Дата закупки |
| supplier_id | TEXT FK | → suppliers |
| supplier_name | TEXT | Имя поставщика |
| material_grade | TEXT | Марка материала |
| volume_tons | REAL | Объём в тоннах |
| price_per_ton | REAL | Цена за тонну |
| currency | TEXT | RUB/USD |
| total_cost | REAL | Общая стоимость |
| delivery_date | TEXT | Факт. дата поставки |
| planned_delivery_date | TEXT | План. дата поставки |
| contract_id | TEXT FK | → contracts |
| transport_type | TEXT | Тип транспорта |
| incoterm | TEXT | Инкотермс |
| warehouse | TEXT | Склад |
| plant | TEXT | БААЗ/СААЗ/БрАЗ |
| status | TEXT | delivered/in_transit/... |
| notes | REAL | Заметки |

### `quality` — Качество (60 rows)

| Колонка | Тип | Описание |
|---------|-----|----------|
| purchase_id | TEXT PK/FK | → purchases |
| analysis_date | TEXT | Дата анализа |
| softening_temp_c | REAL | Темп. размягчения (°C) |
| ash_content_pct | REAL | Зольность (%) |
| carbon_content_pct | REAL | Углерод (%) |
| toluene_insolubles_pct | REAL | TI (%) |
| quinoline_insolubles_pct | REAL | QI (%) |
| density_g_cm3 | REAL | Плотность (г/см³) |
| moisture_pct | REAL | Влажность (%) |
| sulfur_pct | REAL | Сера (%) |
| metanthracene_pct | REAL | Метилантрацен (%) |
| pass_tu | INTEGER | Соответствие ТУ (1/0) |
| tu_number | TEXT | Номер ТУ |
| lab_name | TEXT | Лаборатория |
| non_conformance_note | TEXT | Описание несоответствия |

### `suppliers` — Поставщики (7 rows)

| Колонка | Тип | Описание |
|---------|-----|----------|
| supplier_id | TEXT PK | SUP-001...SUP-007 |
| name | TEXT | Название |
| country | TEXT | Страна |
| city | TEXT | Город |
| production_capacity_tons_year | INTEGER | Мощность тонн/год |
| reliability_score | REAL | Надёжность (0-100) |
| payment_terms_days | INTEGER | Условия оплаты (дней) |
| quality_rating | REAL | Качественная оценка |
| certifications | TEXT | Сертификаты |
| contact_person | TEXT | Контакт |
| contact_email | TEXT | Email |
| contract_types | TEXT | Типы контрактов |
| is_active | INTEGER | Активен (0/1) |

### `market_prices` — Рыночные цены (72 rows)

| Колонка | Тип | Описание |
|---------|-----|----------|
| date | TEXT | Дата |
| region | TEXT | Россия/Китай |
| grade | TEXT | Марка |
| price_usd_per_mt | REAL | Цена USD/м.т. |
| price_rub_per_ton | REAL | Цена RUB/т |
| source | TEXT | Источник |
| basis | TEXT | Базис |

### `production_plan` — План производства (54 rows)

| Колонка | Тип | Описание |
|---------|-----|----------|
| month | TEXT | YYYY-MM |
| plant | TEXT | Площадка |
| aluminum_output_tons | REAL | Выпуск Al |
| anode_consumption_factor | REAL | Анодный коэфф. |
| pitch_content_in_anode_pct | INTEGER | Доля пека в аноде (%) |
| pitch_demand_tons | REAL | Потребность в пеке |
| actual_pitch_consumed_tons | REAL | Факт потребления |
| efficiency_pct | REAL | Эффективность |

### `contracts` — Контракты (5 rows)

| Колонка | Тип | Описание |
|---------|-----|----------|
| contract_id | TEXT PK | CTR-001..CTR-005 |
| supplier_id | TEXT FK | → suppliers |
| date_signed / date_start / date_end | TEXT | Период |
| volume_tons | INTEGER | Объём |
| price_per_ton | INTEGER | Базовая цена |
| currency | TEXT | Валюта |
| payment_terms_days | INTEGER | Условия оплаты |
| status | TEXT | active/expired |

### `inventory` — Склад (234 rows)

| Колонка | Тип | Описание |
|---------|-----|----------|
| date | TEXT | Дата снимка |
| plant | TEXT | Площадка |
| warehouse | TEXT | Склад |
| material_type | TEXT | pitch/coke |
| material_grade | TEXT | Марка |
| volume_tons | REAL | Текущий объём |
| min_safety_stock_tons | REAL | Мин. запас |
| max_capacity_tons | REAL | Макс. вместимость |
| days_of_stock | REAL | Дней запаса |

Текущие остатки: `WHERE date = MAX(date)`.

### `logistics` — Логистика (60 rows)

| Колонка | Тип | Описание |
|---------|-----|----------|
| purchase_id | TEXT PK/FK | → purchases |
| ship_date | TEXT | Дата отгрузки |
| current_status | TEXT | in_transit/delayed/arrived |
| eta_date | TEXT | Ожидаемая дата |
| actual_arrival_date | TEXT | Факт. дата |
| transporter | TEXT | Перевозчик |
| deviation_days | INTEGER | Отклонение (дни) |
| deviation_reason | TEXT | Причина задержки |

### `budget_plan` — Бюджет (22 rows)

| Колонка | Тип | Описание |
|---------|-----|----------|
| year | INTEGER | Год |
| quarter | TEXT | Q1-Q4 |
| category | TEXT | КУП-закупка/кокс-закупка |
| plant | TEXT | Площадка или ALL |
| planned_volume_tons | REAL | Плановый объём |
| planned_amount_rub | INTEGER | Плановая сумма (RUB) |

### `petroleum_coke` — Нефтяной кокс (40 rows)

| Колонка | Тип | Описание |
|---------|-----|----------|
| coke_id | TEXT PK | |
| coke_type | TEXT | sponge/needle/fuel |
| sulfur_pct | REAL | Сера (%) |
| ash_content_pct | REAL | Зола (%) |
| volatile_matter_pct | REAL | Летучие (%) |
| real_density | REAL | Плотность |
| cte_coefficient | REAL | КТР |

### `contract_pricing_formulas` — Формулы цен (6 rows)

| Колонка | Тип | Описание |
|---------|-----|----------|
| formula_id | TEXT PK | F-001..F-006 |
| contract_id | TEXT FK | → contracts |
| supplier_id | TEXT FK | → suppliers |
| formula_type | TEXT | fixed/floating/hybrid |
| base_price_value | INTEGER | Базовая цена |
| currency | TEXT | RUB/USD |
| indexation_method | TEXT | CPI/FX/LME/сырьё |
| premium_or_discount | REAL | Премия/скидка (%) |
| volume_discount_threshold_tons | INTEGER | Порог скидки |
| volume_discount_pct | REAL | % скидки |
| logistics_included | TEXT | да/нет |
| logistics_cost_per_ton | INTEGER | Стоимость логистики |
| is_active | INTEGER | Активна (0/1) |

### `global_trade_flows` — Торговые потоки (17 rows)

| Колонка | Тип | Описание |
|---------|-----|----------|
| source_country | TEXT | Страна-источник |
| dest_country | TEXT | Страна назначения |
| material | TEXT | Материал |
| volume_tons | REAL | Объём |
| year | INTEGER | Год |

## Связи между таблицами

```
suppliers ←── purchases
suppliers ←── contracts
suppliers ←── contract_pricing_formulas
contracts ←── purchases
contracts ←── contract_pricing_formulas
purchases ←── quality
purchases ←── logistics
```

## Миграции

Папка `backend/migrations/` пуста — схема создаётся при инициализации БД.

Связанные страницы: [[code/backend-overview]] · [[code/data-service]] · [[domains/procurement]] · [[domains/quality]]
