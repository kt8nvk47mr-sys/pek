---
title: Описание данных GenBI
generated: 2026-07-29 22:31
tags: [data, schema, documentation]
---

# Описание данных GenBI

**Всего таблиц:** 41  
**Всего записей:** 886  
**Связей:** 27

## Содержание

- [achievements](#achievements)
- [alumina](#alumina)
- [anodes](#anodes)
- [argus_prices](#argus_prices)
- [audio_recordings](#audio_recordings)
- [baaninfo_prices](#baaninfo_prices)
- [bauxite](#bauxite)
- [budget_plan](#budget_plan)
- [caustic_soda](#caustic_soda)
- [coal](#coal)
- [contract_pricing_formulas](#contract_pricing_formulas)
- [contracts](#contracts)
- [cryolite_fluorides](#cryolite_fluorides)
- [energy_consumption](#energy_consumption)
- [energy_contracts](#energy_contracts)
- [exchange_rates](#exchange_rates)
- [flux_additives](#flux_additives)
- [gas_contracts](#gas_contracts)
- [global_trade_flows](#global_trade_flows)
- [inventory](#inventory)
- [ligature](#ligature)
- [lme_prices](#lme_prices)
- [logistics](#logistics)
- [market_prices](#market_prices)
- [negotiation_strategies](#negotiation_strategies)
- [negotiations](#negotiations)
- [oil_products](#oil_products)
- [opponent_profiles](#opponent_profiles)
- [opponents](#opponents)
- [petroleum_coke](#petroleum_coke)
- [production_log](#production_log)
- [production_plan](#production_plan)
- [purchases](#purchases)
- [quality](#quality)
- [refractory](#refractory)
- [simulation_sessions](#simulation_sessions)
- [suppliers](#suppliers)
- [transcript_segments](#transcript_segments)
- [transcripts](#transcripts)
- [user_levels](#user_levels)
- [users](#users)

## achievements

- **Записей:** 0
- **Полей:** 7
- **Внешние ключи:** `user_id → users.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `user_id` | INTEGER | ID пользователя |  | ✓ |
| `achievement_type` | TEXT | Тип достижения |  | ✓ |
| `achievement_name` | TEXT | Название достижения |  | ✓ |
| `description` | TEXT | Описание |  |  |
| `points` | INTEGER | Баллы |  |  |
| `unlocked_at` | TEXT | Дата разблокировки |  |  |

## alumina

**Глинозём (Al₂O₃) — промежуточный продукт перед электролизом**

- **Записей:** 5
- **Полей:** 10
- **Внешние ключи:** `supplier_id → suppliers.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `supplier_id` | INTEGER | ID поставщика (внешний ключ) |  |  |
| `grade` | TEXT | Марка |  |  |
| `price_per_ton` | REAL | Цена за тонну |  |  |
| `Al2O3_pct` | REAL | Содержание Al₂O₃, % |  |  |
| `Na2O_pct` | REAL | Содержание Na₂O, % |  |  |
| `Fe2O3_pct` | REAL | Содержание Fe₂O₃, % |  |  |
| `SiO2_pct` | REAL | Содержание SiO₂, % |  |  |
| `LOI_pct` | REAL | Потери при прокаливании, % |  |  |
| `delivery_date` | TEXT | Фактическая дата поставки |  |  |

## anodes

**Сangganоды — расходный материал для электролизных ванн**

- **Записей:** 5
- **Полей:** 8

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `anode_type` | TEXT | Тип анода |  |  |
| `recipe_id` | TEXT | ID рецептуры |  |  |
| `coke_consumption_tons` | REAL | Расход кокса, тонн |  |  |
| `pitch_consumption_tons` | REAL | Расход пека, тонн |  |  |
| `baking_cost` | REAL | Стоимость обжига |  |  |
| `quality_grade` | TEXT | Группа качества |  |  |
| `production_date` | TEXT | Дата производства |  |  |

## argus_prices

**Котировки Argus — международные цены на углеводородное сырьё**

- **Записей:** 26
- **Полей:** 11

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `date` | TEXT | Дата |  |  |
| `product` | TEXT | Продукт |  |  |
| `grade` | TEXT | Марка |  |  |
| `region` | TEXT | Регион котировки |  |  |
| `price_usd_per_ton` | REAL | Цена USD за тонну |  |  |
| `price_rub_per_ton` | REAL | Цена RUB за тонну |  |  |
| `currency` | TEXT | Валюта (RUB/USD/CNY) |  |  |
| `basis` | TEXT | База поставки |  |  |
| `assessment` | TEXT | Оценка (Argus-specific) |  |  |
| `source` | TEXT | Источник котировки |  |  |
| `notes` | TEXT | Комментарии |  |  |

## audio_recordings

**Аудиозаписи переговоров для NLP-анализа**

- **Записей:** 3
- **Полей:** 6
- **Внешние ключи:** `negotiation_id → negotiations.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `negotiation_id` | INTEGER | ID переговоров (внешний ключ) |  |  |
| `file_path` | TEXT | Путь к файлу |  |  |
| `duration_sec` | INTEGER | Длительность, секунды |  |  |
| `format` | TEXT | Формат аудио |  |  |
| `transcription_status` | TEXT | Статус транскрипции |  |  |

## baaninfo_prices

**Котировки BaanInfo — аналитика рынка пека**

- **Записей:** 30
- **Полей:** 10

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `date` | TEXT | Дата |  |  |
| `product` | TEXT | Продукт |  |  |
| `grade` | TEXT | Марка |  |  |
| `region` | TEXT | Регион котировки |  |  |
| `price_usd_per_ton` | REAL | Цена USD за тонну |  |  |
| `price_rub_per_ton` | REAL | Цена RUB за тонну |  |  |
| `currency` | TEXT | Валюта (RUB/USD/CNY) |  |  |
| `basis` | TEXT | База поставки |  |  |
| `source` | TEXT | Источник котировки |  |  |
| `notes` | TEXT | Комментарии |  |  |

## bauxite

**Бокситы — исходная руда для производства глинозёма**

- **Записей:** 5
- **Полей:** 10
- **Внешние ключи:** `supplier_id → suppliers.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `supplier_id` | INTEGER | ID поставщика (внешний ключ) |  |  |
| `deposit` | TEXT | Месторождение |  |  |
| `Al2O3_pct` | REAL | Содержание Al₂O₃, % |  |  |
| `SiO2_pct` | REAL | Содержание SiO₂, % |  |  |
| `Fe2O3_pct` | REAL | Содержание Fe₂O₃, % |  |  |
| `TiO2_pct` | REAL | Содержание TiO₂, % |  |  |
| `price_per_ton` | REAL | Цена за тонну |  |  |
| `moisture_pct` | REAL | Влажность, % |  |  |
| `delivery_date` | TEXT | Фактическая дата поставки |  |  |

## budget_plan

**Годовой бюджет закупок по категориям и площадкам**

- **Записей:** 22
- **Полей:** 8

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `year` | INTEGER | Год |  |  |
| `quarter` | TEXT | Квартал |  |  |
| `category` | TEXT | Категория расходов |  |  |
| `plant` | TEXT | Площадка получения |  |  |
| `planned_volume_tons` | REAL | Плановый объём, тонн |  |  |
| `planned_amount_rub` | INTEGER | Плановая сумма, RUB |  |  |
| `currency` | TEXT | Валюта (RUB/USD/CNY) |  |  |
| `notes` | TEXT | Комментарии |  |  |

## caustic_soda

**Едкий натр (NaOH) — реагент для переработки бокситов**

- **Записей:** 5
- **Полей:** 6
- **Внешние ключи:** `supplier_id → suppliers.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `supplier_id` | INTEGER | ID поставщика (внешний ключ) |  |  |
| `price_per_ton` | REAL | Цена за тонну |  |  |
| `NaOH_concentration_pct` | REAL | Концентрация NaOH, % |  |  |
| `purity_pct` | REAL | Чистота, % |  |  |
| `delivery_date` | TEXT | Фактическая дата поставки |  |  |

## coal

**Уголь коксующийся и уголь для энергетики**

- **Записей:** 5
- **Полей:** 9
- **Внешние ключи:** `supplier_id → suppliers.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `coal_type` | TEXT | Тип угля |  |  |
| `supplier_id` | INTEGER | ID поставщика (внешний ключ) |  |  |
| `price_per_ton` | REAL | Цена за тонну |  |  |
| `calorific_value_kcal` | REAL | Теплота сгорания, ккал |  |  |
| `ash_pct` | REAL |  |  |  |
| `moisture_pct` | REAL | Влажность, % |  |  |
| `sulfur_pct` | REAL | Содержание серы, % |  |  |
| `delivery_date` | TEXT | Фактическая дата поставки |  |  |

## contract_pricing_formulas

**Формулы ценообразования в контрактах (базовая цена + индексация + премии)**

- **Записей:** 6
- **Полей:** 22

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `formula_id` | TEXT | Уникальный ID формулы | ✓ |  |
| `contract_id` | TEXT | Номер контракта (внешний ключ) |  |  |
| `supplier_id` | TEXT | ID поставщика (внешний ключ) |  |  |
| `formula_type` | TEXT | Тип формулы (fixed/indexed/blended) |  |  |
| `base_price_component` | TEXT | Базовая компонента цены |  |  |
| `base_price_value` | INTEGER | Значение базовой цены |  |  |
| `currency` | TEXT | Валюта (RUB/USD/CNY) |  |  |
| `indexation_method` | TEXT | Метод индексации |  |  |
| `indexation_index` | TEXT | Индекс индексации (LME, Argus, ...) |  |  |
| `indexation_frequency` | TEXT | Периодичность индексации |  |  |
| `premium_or_discount` | REAL | Премия/скидка, абсолютная |  |  |
| `premium_pct` | REAL | Премия/скидка, % |  |  |
| `volume_discount_threshold_tons` | INTEGER | Порог объёмной скидки, тонн |  |  |
| `volume_discount_pct` | REAL | Объёмная скидка, % |  |  |
| `penalty_per_day_pct` | REAL | Пеня за просрочку, %/день |  |  |
| `logistics_included` | TEXT | Логистика включена (да/нет) |  |  |
| `logistics_cost_per_ton` | INTEGER | Стоимость логистики, RUB/тонна |  |  |
| `currency_hedge` | TEXT | Хеджирование валюты |  |  |
| `valid_from` | TEXT | Действует с |  |  |
| `valid_to` | TEXT | Действует по |  |  |
| `is_active` | INTEGER | Активен ли поставщик (1=да, 0=нет) |  |  |
| `notes` | TEXT | Комментарии |  |  |

## contracts

**Рамочные и разовые контракты с поставщиками**

- **Записей:** 5
- **Полей:** 16

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `contract_id` | TEXT | Номер контракта (внешний ключ) | ✓ |  |
| `supplier_id` | TEXT | ID поставщика (внешний ключ) |  |  |
| `date_signed` | TEXT | Дата подписания |  |  |
| `date_start` | TEXT | Дата начала действия |  |  |
| `date_end` | TEXT | Дата окончания действия |  |  |
| `volume_tons` | INTEGER | Объём по контракту, тонн |  |  |
| `price_per_ton` | INTEGER | Цена за тонну |  |  |
| `currency` | TEXT | Валюта (RUB/USD/CNY) |  |  |
| `payment_terms_days` | INTEGER | Условия оплаты, дней |  |  |
| `delivery_schedule` | TEXT | График поставок |  |  |
| `quality_requirements` | TEXT | Требования к качеству |  |  |
| `penalty_clause` | TEXT | Штрафные санкции |  |  |
| `status` | TEXT | Статус (delivered/cancelled/pending) |  |  |
| `notes` | TEXT | Комментарии |  |  |
| `material_category` | TEXT |  |  |  |
| `pricing_basis` | TEXT |  |  |  |

## cryolite_fluorides

**Криолит и фториды — электролитная ванна**

- **Записей:** 5
- **Полей:** 7
- **Внешние ключи:** `supplier_id → suppliers.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `material_type` | TEXT | Тип материала (cryolite/aluminum_fluoride) |  |  |
| `supplier_id` | INTEGER | ID поставщика (внешний ключ) |  |  |
| `price_per_ton` | REAL | Цена за тонну |  |  |
| `purity_pct` | REAL | Чистота, % |  |  |
| `moisture_pct` | REAL | Влажность, % |  |  |
| `delivery_date` | TEXT | Фактическая дата поставки |  |  |

## energy_consumption

**Потребление энергоресурсов по площадкам**

- **Записей:** 5
- **Полей:** 8

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `plant_id` | INTEGER | ID площадки |  |  |
| `month` | TEXT | Месяц (YYYY-MM) |  |  |
| `electricity_mwh` | REAL | Электроэнергия, МВт·ч |  |  |
| `gas_m3` | REAL | Газ, м³ |  |  |
| `fuel_tons` | REAL | Топливо, тонн |  |  |
| `production_volume` | REAL | Объём производства |  |  |
| `intensity_kwh_per_ton` | REAL | Энергоёмкость, кВт·ч/тонна |  |  |

## energy_contracts

**Контракты на электроэнергию — тарифы и объёмы**

- **Записей:** 5
- **Полей:** 7
- **Внешние ключи:** `supplier_id → suppliers.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `supplier_id` | INTEGER | ID поставщика (внешний ключ) |  |  |
| `tariff_per_mwh` | REAL | Тариф за МВт·ч |  |  |
| `peak_offpeak_ratio` | REAL | Соотношение пик/полупик |  |  |
| `capacity_mw` | REAL | Мощность, МВт |  |  |
| `voltage_class` | TEXT | Класс напряжения |  |  |
| `period` | TEXT |  |  |  |

## exchange_rates

**Курсы валют (RUB/USD, RUB/CNY)**

- **Записей:** 49
- **Полей:** 5

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `date` | TEXT | Дата |  |  |
| `currency_pair` | TEXT | Валютная пара (RUB/USD) |  |  |
| `rate` | REAL | Курс |  |  |
| `source` | TEXT | Источник котировки |  |  |
| `notes` | TEXT | Комментарии |  |  |

## flux_additives

**Флюсы и присадки — рафинирующие добавки**

- **Записей:** 5
- **Полей:** 6
- **Внешние ключи:** `supplier_id → suppliers.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `material_type` | TEXT | Тип материала (cryolite/aluminum_fluoride) |  |  |
| `supplier_id` | INTEGER | ID поставщика (внешний ключ) |  |  |
| `price_per_ton` | REAL | Цена за тонну |  |  |
| `purity_pct` | REAL | Чистота, % |  |  |
| `delivery_date` | TEXT | Фактическая дата поставки |  |  |

## gas_contracts

**Контракты на газ — энергоснабжение производств**

- **Записей:** 5
- **Полей:** 7
- **Внешние ключи:** `supplier_id → suppliers.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `supplier_id` | INTEGER | ID поставщика (внешний ключ) |  |  |
| `tariff_per_m3` | REAL | Тариф за м³ |  |  |
| `volume_m3` | REAL | Объём, м³ |  |  |
| `heating_value` | REAL | Теплотворная способность |  |  |
| `period` | TEXT |  |  |  |
| `pressure_mpa` | REAL | Давление, МПа |  |  |

## global_trade_flows

**Мировые торговые потоки сырья**

- **Записей:** 17
- **Полей:** 5

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `source_country` | TEXT | Страна-источник |  |  |
| `dest_country` | TEXT | Страна назначения |  |  |
| `material` | TEXT | Материал |  |  |
| `volume_tons` | REAL | Объём по контракту, тонн |  |  |
| `year` | INTEGER | Год |  |  |

## inventory

**Остатки сырья на складах по площадкам**

- **Записей:** 234
- **Полей:** 13

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `date` | TEXT | Дата |  |  |
| `plant` | TEXT | Площадка получения |  |  |
| `warehouse` | TEXT | Склад получения |  |  |
| `material_type` | TEXT | Тип материала (cryolite/aluminum_fluoride) |  |  |
| `material_grade` | TEXT | Марка/тип материала |  |  |
| `volume_tons` | REAL | Объём по контракту, тонн |  |  |
| `min_safety_stock_tons` | REAL | Минимальный запас, тонн |  |  |
| `max_capacity_tons` | REAL | Максимальная вместимость, тонн |  |  |
| `days_of_stock` | REAL | Запас в днях |  |  |
| `notes` | TEXT | Комментарии |  |  |
| `material_category` | TEXT |  |  |  |
| `shelf_life_days` | INTEGER | Срок хранения, дней |  |  |
| `expiration_date` | TEXT | Дата истечения срока |  |  |

## ligature

**Лигатура (сплавы алюминия) — добавки в расплав**

- **Записей:** 5
- **Полей:** 7
- **Внешние ключи:** `supplier_id → suppliers.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `alloy_element` | TEXT | Легирующий элемент |  |  |
| `supplier_id` | INTEGER | ID поставщика (внешний ключ) |  |  |
| `price_per_ton` | REAL | Цена за тонну |  |  |
| `purity_pct` | REAL | Чистота, % |  |  |
| `grade` | TEXT | Марка |  |  |
| `delivery_date` | TEXT | Фактическая дата поставки |  |  |

## lme_prices

**Котировки LME — биржевые цены алюминия**

- **Записей:** 54
- **Полей:** 11

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `date` | TEXT | Дата |  |  |
| `metal` | TEXT | Металл (Al, Cu, ...) |  |  |
| `contract_month` | TEXT | Месяц контракта |  |  |
| `price_usd_per_ton` | REAL | Цена USD за тонну |  |  |
| `currency` | TEXT | Валюта (RUB/USD/CNY) |  |  |
| `exchange` | TEXT | Биржа |  |  |
| `price_type` | TEXT | Тип цены (cash/3month) |  |  |
| `volume_tons` | REAL | Объём по контракту, тонн |  |  |
| `open_interest` | REAL | Открытый интерес |  |  |
| `source` | TEXT | Источник котировки |  |  |
| `notes` | TEXT | Комментарии |  |  |

## logistics

**Трекинг доставки каждой партии**

- **Записей:** 60
- **Полей:** 10

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `purchase_id` | TEXT | Уникальный идентификатор закупки | ✓ |  |
| `ship_date` | TEXT | Дата отгрузки |  |  |
| `current_status` | TEXT | Текущий статус |  |  |
| `eta_date` | TEXT | Ожидаемая дата прибытия |  |  |
| `actual_arrival_date` | TEXT | Фактическая дата прибытия |  |  |
| `transporter` | TEXT | Перевозчик |  |  |
| `transport_number` | TEXT | Номер транспорта |  |  |
| `deviation_days` | INTEGER | Отклонение, дней |  |  |
| `deviation_reason` | TEXT | Причина отклонения |  |  |
| `notes` | TEXT | Комментарии |  |  |

## market_prices

**Рыночные котировки пека для сравнения с нашими закупками**

- **Записей:** 72
- **Полей:** 8

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `date` | TEXT | Дата |  |  |
| `region` | TEXT | Регион котировки |  |  |
| `grade` | TEXT | Марка |  |  |
| `price_usd_per_mt` | REAL | Цена USD за метрическую тонну |  |  |
| `price_rub_per_ton` | REAL | Цена RUB за тонну |  |  |
| `source` | TEXT | Источник котировки |  |  |
| `basis` | TEXT | База поставки |  |  |
| `notes` | TEXT | Комментарии |  |  |

## negotiation_strategies

**Рекомендуемые стратегии переговоров**

- **Записей:** 0
- **Полей:** 7
- **Внешние ключи:** `opponent_id → opponents.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `opponent_id` | INTEGER | ID оппонента (внешний ключ) |  |  |
| `scenario` | TEXT | Сценарий |  |  |
| `recommended_approach` | TEXT | Рекомендуемый подход |  |  |
| `dos_and_donts` | TEXT | Что делать / чего избегать |  |  |
| `opening_lines` | TEXT | Вступительные фразы |  |  |
| `concessions_strategy` | TEXT | Стратегия уступок |  |  |

## negotiations

**Журнал переговоров с поставщиками**

- **Записей:** 3
- **Полей:** 8
- **Внешние ключи:** `opponent_id → opponents.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `opponent_id` | INTEGER | ID оппонента (внешний ключ) |  |  |
| `date` | TEXT | Дата |  |  |
| `topic` | TEXT | Тема переговоров |  |  |
| `our_goals` | TEXT | Наши цели |  |  |
| `outcome` | TEXT | Исход переговоров |  |  |
| `notes` | TEXT | Комментарии |  |  |
| `audio_file_path` | TEXT | Путь к аудиофайлу |  |  |

## oil_products

**Нефтепродукты (мазут, солярка) — энергетическое сырьё**

- **Записей:** 5
- **Полей:** 8
- **Внешние ключи:** `supplier_id → suppliers.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `product_type` | TEXT | Тип нефтепродукта |  |  |
| `supplier_id` | INTEGER | ID поставщика (внешний ключ) |  |  |
| `price_per_ton` | REAL | Цена за тонну |  |  |
| `density` | REAL | Плотность |  |  |
| `sulfur_pct` | REAL | Содержание серы, % |  |  |
| `flash_point` | REAL | Температура вспышки |  |  |
| `delivery_date` | TEXT | Фактическая дата поставки |  |  |

## opponent_profiles

**NLP-профили оппонентов (стиль, тактики, слабости)**

- **Записей:** 0
- **Полей:** 10
- **Внешние ключи:** `opponent_id → opponents.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `opponent_id` | INTEGER | ID оппонента (внешний ключ) |  |  |
| `negotiation_style` | TEXT | Стиль ведения переговоров |  |  |
| `pressure_tactics` | TEXT | Тактики давления |  |  |
| `weaknesses` | TEXT | Слабые стороны |  |  |
| `strengths` | TEXT | Сильные стороны |  |  |
| `communication_patterns` | TEXT | Паттерны коммуникации |  |  |
| `risk_tolerance` | TEXT | Тolerantность к рискам |  |  |
| `created_at` | TEXT | Дата создания записи |  |  |
| `updated_at` | TEXT | Дата обновления записи |  |  |

## opponents

**Каталог оппонентов для переговоров (Digital Twin)**

- **Записей:** 3
- **Полей:** 8
- **Внешние ключи:** `supplier_id → suppliers.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `supplier_id` | INTEGER | ID поставщика (внешний ключ) |  |  |
| `name` | TEXT | Название |  |  |
| `role` | TEXT | Должность/роль |  |  |
| `company` | TEXT | Компания |  |  |
| `contact_info` | TEXT | Контактная информация |  |  |
| `notes` | TEXT | Комментарии |  |  |
| `created_at` | TEXT | Дата создания записи |  |  |

## petroleum_coke

**Закупки нефтяного кокса (вторичное сырьё для анодов)**

- **Записей:** 40
- **Полей:** 14

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `coke_id` | TEXT | Уникальный ID закупки кокса | ✓ |  |
| `date` | TEXT | Дата |  |  |
| `supplier_id` | TEXT | ID поставщика (внешний ключ) |  |  |
| `supplier_name` | TEXT | Название поставщика |  |  |
| `coke_type` | TEXT | Тип кокса (fuel/calcined/green) |  |  |
| `volume_tons` | REAL | Объём по контракту, тонн |  |  |
| `price_per_ton` | REAL | Цена за тонну |  |  |
| `currency` | TEXT | Валюта (RUB/USD/CNY) |  |  |
| `sulfur_pct` | REAL | Содержание серы, % |  |  |
| `ash_content_pct` | REAL | Зольность, % |  |  |
| `volatile_matter_pct` | REAL | Летучие вещества, % |  |  |
| `real_density` | REAL | Истинная плотность |  |  |
| `cte_coefficient` | REAL | Коэффициент теплового расширения |  |  |
| `status` | TEXT | Статус (delivered/cancelled/pending) |  |  |

## production_log

**Журнал инцидентов производства (брак, простои, рекламации)**

- **Записей:** 23
- **Полей:** 18

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `incident_id` | TEXT | Уникальный ID инцидента | ✓ |  |
| `date` | TEXT | Дата |  |  |
| `plant` | TEXT | Площадка получения |  |  |
| `line` | TEXT | Производственная линия |  |  |
| `shift` | TEXT | Смена |  |  |
| `incident_type` | TEXT | Тип инцидента (defect/downtime/quality) |  |  |
| `severity` | TEXT | Серьёзность (low/medium/high/critical) |  |  |
| `description` | TEXT | Описание |  |  |
| `root_cause` | TEXT | Корневая причина |  |  |
| `ash_content_pct` | REAL | Зольность, % |  |  |
| `pitch_grade` | TEXT | Марка пека (если связана) |  |  |
| `supplier_name` | TEXT | Название поставщика |  |  |
| `downtime_hours` | REAL | Простой, часов |  |  |
| `defect_tons` | REAL | Брак, тонн |  |  |
| `corrective_action` | TEXT | Корректирующее действие |  |  |
| `status` | TEXT | Статус (delivered/cancelled/pending) |  |  |
| `resolved_date` | TEXT | Дата урегулирования |  |  |
| `notes` | TEXT | Комментарии |  |  |

## production_plan

**План производства алюминия и потребности в пеке**

- **Записей:** 54
- **Полей:** 9

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `month` | TEXT | Месяц (YYYY-MM) |  |  |
| `plant` | TEXT | Площадка получения |  |  |
| `aluminum_output_tons` | REAL | План выпуска алюминия, тонн |  |  |
| `anode_consumption_factor` | REAL | Коэффициент расхода анодов |  |  |
| `pitch_content_in_anode_pct` | INTEGER | Содержание пека в аноде, % |  |  |
| `pitch_demand_tons` | REAL | Потребность в пеке, тонн |  |  |
| `actual_pitch_consumed_tons` | REAL | Фактически израсходовано пека, тонн |  |  |
| `efficiency_pct` | REAL | Коэффициент эффективности, % |  |  |
| `notes` | TEXT | Комментарии |  |  |

## purchases

**История закупок сырья — основной датасет для аналитики закупок**

- **Записей:** 60
- **Полей:** 20

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `purchase_id` | TEXT | Уникальный идентификатор закупки | ✓ |  |
| `date` | TEXT | Дата |  |  |
| `supplier_id` | TEXT | ID поставщика (внешний ключ) |  |  |
| `supplier_name` | TEXT | Название поставщика |  |  |
| `material_grade` | TEXT | Марка/тип материала |  |  |
| `volume_tons` | REAL | Объём по контракту, тонн |  |  |
| `price_per_ton` | REAL | Цена за тонну |  |  |
| `currency` | TEXT | Валюта (RUB/USD/CNY) |  |  |
| `total_cost` | REAL | Общая стоимость |  |  |
| `delivery_date` | TEXT | Фактическая дата поставки |  |  |
| `planned_delivery_date` | TEXT | Плановая дата поставки |  |  |
| `contract_id` | TEXT | Номер контракта (внешний ключ) |  |  |
| `transport_type` | TEXT | Тип транспорта (ж/д, авто, море) |  |  |
| `incoterm` | TEXT | Условия поставки (Incoterms) |  |  |
| `warehouse` | TEXT | Склад получения |  |  |
| `plant` | TEXT | Площадка получения |  |  |
| `status` | TEXT | Статус (delivered/cancelled/pending) |  |  |
| `notes` | TEXT | Комментарии |  |  |
| `material_category` | TEXT |  |  |  |
| `unit` | TEXT |  |  |  |

## quality

**Результаты лабораторного анализа качества каждой поставки**

- **Записей:** 43
- **Полей:** 16

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `purchase_id` | TEXT | Уникальный идентификатор закупки | ✓ |  |
| `analysis_date` | TEXT | Дата анализа |  |  |
| `softening_temp_c` | REAL | Температура размягчения, °C |  |  |
| `ash_content_pct` | REAL | Зольность, % |  |  |
| `carbon_content_pct` | REAL | Содержание углерода, % |  |  |
| `toluene_insolubles_pct` | REAL | Нерастворимые в толуоле, % |  |  |
| `quinoline_insolubles_pct` | REAL | Нерастворимые в хинолине, % |  |  |
| `density_g_cm3` | REAL | Плотность, г/см³ |  |  |
| `moisture_pct` | REAL | Влажность, % |  |  |
| `sulfur_pct` | REAL | Содержание серы, % |  |  |
| `metanthracene_pct` | REAL | Метилантрацен, % |  |  |
| `pass_tu` | INTEGER | Соответствие ТУ (1=да, 0=нет) |  |  |
| `tu_number` | TEXT | Номер ТУ/ГОСТ |  |  |
| `lab_name` | TEXT | Название лаборатории |  |  |
| `non_conformance_note` | TEXT | Описание несоответствия |  |  |
| `material_category` | TEXT |  |  |  |

## refractory

**Огнеупорные материалы — футеровка электролизных ванн**

- **Записей:** 5
- **Полей:** 7
- **Внешние ключи:** `supplier_id → suppliers.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `material_type` | TEXT | Тип материала (cryolite/aluminum_fluoride) |  |  |
| `supplier_id` | INTEGER | ID поставщика (внешний ключ) |  |  |
| `price_per_ton` | REAL | Цена за тонну |  |  |
| `lifespan_hours` | REAL | Срок службы, часов |  |  |
| `temperature_rating` | REAL | Рабочая температура, °C |  |  |
| `delivery_date` | TEXT | Фактическая дата поставки |  |  |

## simulation_sessions

**Сессии тренировки с AI-оппонентом**

- **Записей:** 0
- **Полей:** 8
- **Внешние ключи:** `user_id → users.id`, `opponent_id → opponents.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `user_id` | INTEGER | ID пользователя |  |  |
| `opponent_id` | INTEGER | ID оппонента (внешний ключ) |  |  |
| `scenario` | TEXT | Сценарий |  |  |
| `messages` | TEXT | Сообщения сессии (JSON) |  |  |
| `score` | REAL | Оценка (0-100) |  |  |
| `feedback` | TEXT | Обратная связь |  |  |
| `created_at` | TEXT | Дата создания записи |  |  |

## suppliers

**Справочник поставщиков сырья (единственный для всех типов)**

- **Записей:** 12
- **Полей:** 16

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `supplier_id` | TEXT | ID поставщика (внешний ключ) | ✓ |  |
| `name` | TEXT | Название |  |  |
| `country` | TEXT | Страна |  |  |
| `city` | TEXT | Город |  |  |
| `production_capacity_tons_year` | INTEGER | Производственная мощность, тонн/год |  |  |
| `reliability_score` | REAL | Индекс надёжности (0-100) |  |  |
| `payment_terms_days` | INTEGER | Условия оплаты, дней |  |  |
| `quality_rating` | REAL | Средний балл качества (0-5) |  |  |
| `certifications` | TEXT | Сертификаты (через |) |  |  |
| `contact_person` | TEXT | Контактное лицо |  |  |
| `contact_email` | TEXT | Email |  |  |
| `contract_types` | TEXT | Типы контрактов |  |  |
| `material_category` | TEXT |  |  |  |
| `is_active` | INTEGER | Активен ли поставщик (1=да, 0=нет) |  |  |
| `notes` | TEXT | Комментарии |  |  |
| `category` | TEXT | Категория расходов |  |  |

## transcript_segments

**Сегменты транскрипции (по спикерам и временным меткам)**

- **Записей:** 0
- **Полей:** 7
- **Внешние ключи:** `transcript_id → transcripts.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `transcript_id` | INTEGER | ID транскрипции (внешний ключ) |  |  |
| `speaker` | TEXT | Спикер |  |  |
| `text` | TEXT | Полный текст |  |  |
| `start_time` | REAL | Время начала, сек |  |  |
| `end_time` | REAL | Время окончания, сек |  |  |
| `sentiment` | TEXT | Тональность (positive/negative/neutral) |  |  |

## transcripts

**Транскрипции аудиозаписей**

- **Записей:** 2
- **Полей:** 6
- **Внешние ключи:** `recording_id → audio_recordings.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `recording_id` | INTEGER | ID записи (внешний ключ) |  |  |
| `text` | TEXT | Полный текст |  |  |
| `language` | TEXT | Язык |  |  |
| `word_count` | INTEGER | Количество слов |  |  |
| `created_at` | TEXT | Дата создания записи |  |  |

## user_levels

- **Записей:** 0
- **Полей:** 6
- **Внешние ключи:** `user_id → users.id`

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `user_id` | INTEGER | ID пользователя | ✓ |  |
| `level` | INTEGER | Уровень |  |  |
| `experience` | INTEGER | Опыт |  |  |
| `total_sessions` | INTEGER | Всего сессий |  |  |
| `total_score` | REAL | Общий балл |  |  |
| `updated_at` | TEXT | Дата обновления записи |  |  |

## users

- **Записей:** 3
- **Полей:** 6

| Поле | Тип | Описание | PK | NOT NULL |
|------|-----|----------|:--:|:--------:|
| `id` | INTEGER |  | ✓ |  |
| `username` | TEXT |  |  | ✓ |
| `password_hash` | TEXT |  |  | ✓ |
| `role` | TEXT | Должность/роль |  | ✓ |
| `display_name` | TEXT |  |  |  |
| `created_at` | TEXT | Дата создания записи |  |  |

## Связи между таблицами

| От | К полю | К таблице | К полю | Тип |
|-----|--------|-----------|--------|-----|
| `bauxite` | `supplier_id` | `suppliers` | `id` | FK |
| `alumina` | `supplier_id` | `suppliers` | `id` | FK |
| `oil_products` | `supplier_id` | `suppliers` | `id` | FK |
| `coal` | `supplier_id` | `suppliers` | `id` | FK |
| `gas_contracts` | `supplier_id` | `suppliers` | `id` | FK |
| `energy_contracts` | `supplier_id` | `suppliers` | `id` | FK |
| `caustic_soda` | `supplier_id` | `suppliers` | `id` | FK |
| `cryolite_fluorides` | `supplier_id` | `suppliers` | `id` | FK |
| `ligature` | `supplier_id` | `suppliers` | `id` | FK |
| `flux_additives` | `supplier_id` | `suppliers` | `id` | FK |
| `refractory` | `supplier_id` | `suppliers` | `id` | FK |
| `opponents` | `supplier_id` | `suppliers` | `id` | FK |
| `negotiations` | `opponent_id` | `opponents` | `id` | FK |
| `audio_recordings` | `negotiation_id` | `negotiations` | `id` | FK |
| `transcripts` | `recording_id` | `audio_recordings` | `id` | FK |
| `transcript_segments` | `transcript_id` | `transcripts` | `id` | FK |
| `opponent_profiles` | `opponent_id` | `opponents` | `id` | FK |
| `negotiation_strategies` | `opponent_id` | `opponents` | `id` | FK |
| `simulation_sessions` | `user_id` | `users` | `id` | FK |
| `simulation_sessions` | `opponent_id` | `opponents` | `id` | FK |
| `achievements` | `user_id` | `users` | `id` | FK |
| `user_levels` | `user_id` | `users` | `id` | FK |
| `purchases` | `purchase_id` | `quality` | `purchase_id` | 1:1 |
| `purchases` | `purchase_id` | `logistics` | `purchase_id` | 1:1 |
| `purchases` | `plant` | `production_plan` | `plant` | N:1 |
| `market_prices` | `date` | `lme_prices` | `date` | M:N (логическая) |
| `quality` | `date` | `production_log` | `date` | M:N (логическая) |
