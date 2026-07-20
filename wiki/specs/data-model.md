---
title: Модель данных — ER-диаграмма
type: spec
created: 2026-07-18
updated: 2026-07-18
sources:
  - data/DATA_SPEC.md
  - pitch_bi.db
tags: [data, model, er-diagram, mermaid, schema]
---

# Модель данных GenBI

## ER-диаграмма (Mermaid)

```mermaid
erDiagram
    %% === MVP ТАБЛИЦЫ ===

    suppliers {
        TEXT supplier_id PK
        TEXT name
        TEXT country
        TEXT city
        INT production_capacity_tons_year
        REAL reliability_score
        INT payment_terms_days
        REAL quality_rating
        TEXT certifications
        TEXT contact_person
        TEXT contact_email
        TEXT contract_types
        INT is_active
        TEXT notes
    }

    purchases {
        TEXT purchase_id PK
        TEXT date
        TEXT supplier_id FK
        TEXT supplier_name
        TEXT material_grade
        REAL volume_tons
        REAL price_per_ton
        TEXT currency
        REAL total_cost
        TEXT delivery_date
        TEXT planned_delivery_date
        TEXT contract_id FK
        TEXT transport_type
        TEXT incoterm
        TEXT warehouse
        TEXT plant
        TEXT status
        TEXT notes
    }

    quality {
        TEXT purchase_id PK_FK
        TEXT analysis_date
        REAL softening_temp_c
        REAL ash_content_pct
        REAL carbon_content_pct
        REAL toluene_insolubles_pct
        REAL quinoline_insolubles_pct
        REAL density_g_cm3
        REAL moisture_pct
        REAL sulfur_pct
        REAL metanthracene_pct
        INT pass_tu
        TEXT tu_number
        TEXT lab_name
        TEXT non_conformance_note
    }

    market_prices {
        TEXT date
        TEXT region
        TEXT grade
        REAL price_usd_per_mt
        REAL price_rub_per_ton
        TEXT source
        TEXT basis
        TEXT notes
    }

    production_plan {
        TEXT month
        TEXT plant
        REAL aluminum_output_tons
        REAL anode_consumption_factor
        INT pitch_content_in_anode_pct
        REAL pitch_demand_tons
        REAL actual_pitch_consumed_tons
        REAL efficiency_pct
        TEXT notes
    }

    contracts {
        TEXT contract_id PK
        TEXT supplier_id FK
        TEXT date_signed
        TEXT date_start
        TEXT date_end
        INT volume_tons
        INT price_per_ton
        TEXT currency
        INT payment_terms_days
        TEXT delivery_schedule
        TEXT quality_requirements
        TEXT penalty_clause
        TEXT status
        TEXT notes
    }

    %% === POST-MVP ТАБЛИЦЫ ===

    inventory {
        TEXT date
        TEXT plant
        TEXT warehouse
        TEXT material_type
        TEXT material_grade
        REAL volume_tons
        REAL min_safety_stock_tons
        REAL max_capacity_tons
        REAL days_of_stock
        TEXT notes
    }

    logistics {
        TEXT purchase_id PK_FK
        TEXT ship_date
        TEXT current_status
        TEXT eta_date
        TEXT actual_arrival_date
        TEXT transporter
        TEXT transport_number
        INT deviation_days
        TEXT deviation_reason
        TEXT notes
    }

    budget_plan {
        INT year
        TEXT quarter
        TEXT category
        TEXT plant
        REAL planned_volume_tons
        INT planned_amount_rub
        TEXT currency
        TEXT notes
    }

    contract_pricing_formulas {
        TEXT formula_id PK
        TEXT contract_id FK
        TEXT supplier_id FK
        TEXT formula_type
        TEXT base_price_component
        INT base_price_value
        TEXT currency
        TEXT indexation_method
        TEXT indexation_index
        TEXT indexation_frequency
        REAL premium_or_discount
        REAL premium_pct
        INT volume_discount_threshold_tons
        REAL volume_discount_pct
        REAL penalty_per_day_pct
        TEXT logistics_included
        INT logistics_cost_per_ton
        TEXT currency_hedge
        TEXT valid_from
        TEXT valid_to
        INT is_active
        TEXT notes
    }

    petroleum_coke {
        TEXT coke_id PK
        TEXT date
        TEXT supplier_id FK
        TEXT supplier_name
        TEXT coke_type
        REAL volume_tons
        REAL price_per_ton
        TEXT currency
        REAL sulfur_pct
        REAL ash_content_pct
        REAL volatile_matter_pct
        REAL real_density
        REAL cte_coefficient
        TEXT status
    }

    %% === ВИТРИНЫ (IT-ОТДЕЛ) ===

    lme_prices {
        TEXT date
        TEXT metal
        TEXT contract_month
        REAL price_usd_per_ton
        TEXT currency
        TEXT exchange
        TEXT price_type
        REAL volume_tons
        REAL open_interest
        TEXT source
        TEXT notes
    }

    production_log {
        TEXT incident_id PK
        TEXT date
        TEXT plant
        TEXT line
        TEXT shift
        TEXT incident_type
        TEXT severity
        TEXT description
        TEXT root_cause
        REAL ash_content_pct
        TEXT pitch_grade
        TEXT supplier_name
        REAL downtime_hours
        REAL defect_tons
        TEXT corrective_action
        TEXT status
        TEXT resolved_date
        TEXT notes
    }

    global_trade_flows {
        TEXT source_country
        TEXT dest_country
        TEXT material
        REAL volume_tons
        INT year
    }

    exchange_rates {
        TEXT date
        TEXT currency_pair
        REAL rate
        TEXT source
        TEXT notes
    }

    baaninfo_prices {
        TEXT date
        TEXT product
        TEXT grade
        TEXT region
        REAL price_usd_per_ton
        REAL price_rub_per_ton
        TEXT currency
        TEXT basis
        TEXT source
        TEXT notes
    }

    argus_prices {
        TEXT date
        TEXT product
        TEXT grade
        TEXT region
        REAL price_usd_per_ton
        REAL price_rub_per_ton
        TEXT currency
        TEXT basis
        TEXT assessment
        TEXT source
        TEXT notes
    }

    %% === СВЯЗИ ===

    suppliers ||--o{ purchases : "supplier_id"
    suppliers ||--o{ contracts : "supplier_id"
    suppliers ||--o{ contract_pricing_formulas : "supplier_id"
    suppliers ||--o{ petroleum_coke : "supplier_id"

    contracts ||--o{ purchases : "contract_id"
    contracts ||--o{ contract_pricing_formulas : "contract_id"

    purchases ||--o| quality : "purchase_id"
    purchases ||--o| logistics : "purchase_id"

    %% Связи по plant
    production_plan ||--o{ inventory : "plant"
    production_plan ||--o{ production_log : "plant"
    purchases }o--|| production_plan : "plant"

    %% Связи по date (логические)
    market_prices }o--o{ lme_prices : "date (корреляция)"
    quality }o--o{ production_log : "date (корреляция)"
```

## Сводная таблица связей

| From | To | Тип | Описание |
|------|-----|-----|----------|
| `suppliers` | `purchases` | 1:N | Поставщик → Закупки |
| `suppliers` | `contracts` | 1:N | Поставщик → Контракты |
| `suppliers` | `contract_pricing_formulas` | 1:N | Поставщик → Формулы цен |
| `suppliers` | `petroleum_coke` | 1:N | Поставщик → Закупки кокса |
| `contracts` | `purchases` | 1:N | Контракт → Закупки |
| `contracts` | `contract_pricing_formulas` | 1:N | Контракт → Формулы цен |
| `purchases` | `quality` | 1:1 | Закупка → Анализ качества |
| `purchases` | `logistics` | 1:1 | Закупка → Трекинг |
| `production_plan` | `inventory` | 1:N | План → Остатки (по plant) |
| `production_plan` | `production_log` | 1:N | План → Инциденты (по plant) |
| `market_prices` | `lme_prices` | M:N | Цены пека ↔ LME (по date) |
| `quality` | `production_log` | M:N | Качество ↔ Инциденты (по date) |

## Статистика БД

| Таблица | Записей | Описание |
|---------|---------|----------|
| purchases | 60 | Закупки КУП |
| quality | 60 | Лабораторные анализы |
| suppliers | 12 | Поставщики |
| market_prices | 72 | Рыночные цены пека |
| production_plan | 54 | План производства Al |
| contracts | 5 | Контракты |
| inventory | 234 | Остатки на складах |
| logistics | 60 | Трекинг поставок |
| budget_plan | 22 | Бюджет |
| contract_pricing_formulas | 6 | Формулы цен |
| petroleum_coke | 40 | Закупки кокса |
| lme_prices | 54 | Цены LME |
| production_log | 23 | Инциденты производства |
| global_trade_flows | 17 | Торговые потоки |
| exchange_rates | 46 | Курсы валют |
| baaninfo_prices | 30 | Котировки BaanInfo |
| argus_prices | 26 | Котировки Argus |
| **ИТОГО** | **821** | |
