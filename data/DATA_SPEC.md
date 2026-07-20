# Спецификация данных для Generative BI MVP — Закупки КУП

## Обзор

Приложение работает с 17 датасетами. Все файлы загружаются в `data/` директорию.
Форматы: CSV (UTF-8, разделитель `;`), XLSX, JSON.

Датасеты делятся на два уровня:
- **MVP (6 датасетов):** purchases, quality, suppliers, market_prices, production_plan, contracts
- **Post-MVP (5 датасетов):** inventory, logistics, budget_plan, contract_pricing_formulas, petroleum_coke
- **Внешние данные (3 датасета):** exchange_rates, baaninfo_prices, argus_prices
- **Витрины (IT-отдел):** lme_prices, production_log
- **Прочее (2 датасета):** global_trade_flows

---

## 1. Закупки (`purchases.csv`)

**Назначение:** История закупок каменноугольного пека — основной датасет для аналитики.

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `purchase_id` | string | Уникальный ID закупки | Да | `PUR-2025-001` |
| `date` | date | Дата закупки (YYYY-MM-DD) | Да | `2025-03-15` |
| `supplier_id` | string | ID поставщика (ссылка на suppliers) | Да | `SUP-001` |
| `supplier_name` | string | Название поставщика | Да | `РусКокс` |
| `material_grade` | string | Марка/тип пека | Да | `ПЕК-А` |
| `volume_tons` | float | Объём, тонн | Да | `500.0` |
| `price_per_ton` | float | Цена за тонну | Да | `45000.00` |
| `currency` | string | Валюта (RUB/USD/CNY) | Да | `RUB` |
| `total_cost` | float | Общая стоимость | Нет | `22500000.00` |
| `delivery_date` | date | Фактическая дата поставки | Нет | `2025-04-01` |
| `planned_delivery_date` | date | Плановая дата поставки | Нет | `2025-03-28` |
| `contract_id` | string | Номер контракта | Нет | `KC-2025-042` |
| `transport_type` | string | Тип транспорта (ж/д, авто, море) | Нет | `ж/д` |
| `incoterm` | string | Условия поставки | Нет | `CIP` |
| `warehouse` | string | Склад получения | Нет | `Братск-1` |
| `plant` | string | Площадка получения (ссылка на inventory/production_plan) | Да | `БААЗ` |
| `status` | string | Статус (delivered/cancelled/pending) | Да | `delivered` |
| `notes` | string | Комментарии | Нет | `Срочная закупка` |

---

## 2. Качество (`quality.csv`)

**Назначение:** Результаты лабораторного анализа качества каждой поставки.

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `purchase_id` | string | Ссылка на закупку | Да | `PUR-2025-001` |
| `analysis_date` | date | Дата анализа | Да | `2025-04-02` |
| `softening_temp_c` | float | Температура размягчения, °C | Да | `85.5` |
| `ash_content_pct` | float | Зольность, % | Да | `0.18` |
| `carbon_content_pct` | float | Содержание углерода, % | Да | `28.5` |
| `toluene_insolubles_pct` | float | Нерастворимые в толуоле, % | Нет | `12.3` |
| `quinoline_insolubles_pct` | float | Нерастворимые в хинолине, % | Нет | `3.2` |
| `density_g_cm3` | float | Плотность, г/см³ | Нет | `1.28` |
| `moisture_pct` | float | Влажность, % | Нет | `0.3` |
| `sulfur_pct` | float | Сера, % | Нет | `0.55` |
| `metanthracene_pct` | float | Метилантрацен, % | Нет | `8.1` |
| `pass_tu` | boolean | Соответствие ТУ (да/нет) | Да | `true` |
| `tu_number` | string | Номер ТУ/ГОСТ | Нет | `ТУ 14-1-53-95` |
| `lab_name` | string | Название лаборатории | Нет | `ЦЛКП-1` |
| `non_conformance_note` | string | Описание несоответствия | Нет | `Зольность выше нормы` |

---

## 3. Поставщики (`suppliers.csv`)

**Назначение:** Справочник поставщиков пека и нефтяного кокса. Единый справочник для всех типов сырья.

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `supplier_id` | string | Уникальный ID | Да | `SUP-001` |
| `name` | string | Название | Да | `РусКокс` |
| `country` | string | Страна | Да | `Россия` |
| `city` | string | Город | Нет | `Новосибирск` |
| `production_capacity_tons_year` | float | Мощность, тонн/год | Нет | `120000` |
| `reliability_score` | float | Индекс надёжности (0-100) | Нет | `87.5` |
| `payment_terms_days` | int | Отсрочка платежа, дней | Нет | `30` |
| `quality_rating` | float | Средний балл качества (0-5) | Нет | `4.2` |
| `certifications` | string | Сертификаты (через `|`) | Нет | `ISO 9001|ISO 14001` |
| `contact_person` | string | Контактное лицо | Нет | `Иванов И.И.` |
| `contact_email` | string | Email | Нет | `info@ruskoks.ru` |
| `contract_types` | string | Типы контрактов | Нет | `поставка, рамочный` |
| `is_active` | boolean | Активен ли поставщик | Да | `true` |
| `notes` | string | Примечания | Нет | `Крупнейший в Сибири` |

**Поставщики (12 записей):**
- Россия (5): РусКокс, КузбассКокс, ЕВРАЗ-ЗапСибКокс, Rosneft, Лукойл
- США (3): Rain Carbon, Koppers, ExxonMobil, GrafTech
- Индия (1): Himadri Speciality
- Чехия (1): Deza
- Япония (1): JFE Chemical

---

## 4. Рыночные цены (`market_prices.csv`)

**Назначение:** Рыночные котировки пека для сравнения с нашими закупками.

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `date` | date | Дата котировки | Да | `2025-06-01` |
| `region` | string | Регион | Да | `Россия` |
| `grade` | string | Марка пека | Нет | `алюминиевый` |
| `price_usd_per_mt` | float | Цена, USD/тонна | Да | `480.00` |
| `price_rub_per_ton` | float | Цена, RUB/тонна (опционально) | Нет | `45000.00` |
| `source` | string | Источник котировки | Да | `Intratec` |
| `basis` | string | Базис поставки (FOB/CIF/EXW) | Нет | `CIF` |
| `notes` | string | Примечания | Нет | `Q2 2025` |

---

## 5. Производственный план (`production_plan.csv`)

**Назначение:** План производства алюминия для расчёта потребности в пеке.

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `month` | date | Месяц (YYYY-MM-01) | Да | `2025-07-01` |
| `plant` | string | Площадка/завод | Да | `БААЗ` |
| `aluminum_output_tons` | float | План выпуска алюминия, тонн | Да | `42000` |
| `anode_consumption_factor` | float | Анодный коэффициент (т анода/т Al) | Нет | `0.55` |
| `pitch_content_in_anode_pct` | float | % пека в анодной массе | Нет | `28` |
| `pitch_demand_tons` | float | Расчётная потребность в пеке (тонн) | Нет | `6468` |
| `actual_pitch_consumed_tons` | float | Фактический расход пека | Нет | `6200` |
| `efficiency_pct` | float | Коэффициент использования, % | Нет | `95.8` |
| `notes` | string | Примечания | Нет | `Простой в августе` |

---

## 6. Контракты (`contracts.csv`)

**Назначение:** Условия контрактов на поставку.

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `contract_id` | string | Номер контракта | Да | `KC-2025-042` |
| `supplier_id` | string | ID поставщика | Да | `SUP-001` |
| `date_signed` | date | Дата подписания | Да | `2025-01-15` |
| `date_start` | date | Дата начала | Да | `2025-01-01` |
| `date_end` | date | Дата окончания | Да | `2025-12-31` |
| `volume_tons` | float | Общий объём, тонн | Нет | `6000` |
| `price_per_ton` | float | Цена за тонну | Нет | `44000` |
| `currency` | string | Валюта | Нет | `RUB` |
| `payment_terms_days` | int | Отсрочка, дней | Нет | `30` |
| `delivery_schedule` | string | График поставок | Нет | `ежемесячно по 500т` |
| `quality_requirements` | string | Требования к качеству | Нет | `зольность <0.3%` |
| `penalty_clause` | string | Штрафные санкции | Нет | `0.1% за день просрочки` |
| `status` | string | Статус (active/completed/terminated) | Да | `active` |
| `notes` | string | Примечания | Нет | `Рамочный контракт` |

---

## 7. Остатки на складах (`inventory.csv`)

**Назначение:** Текущие и исторические остатки пека на складах — критично для вопросов "хватит ли до следующей поставки".

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `date` | date | Дата снятия остатка | Да | `2025-07-01` |
| `plant` | string | Площадка/завод | Да | `Братск-1` |
| `warehouse` | string | Склад | Нет | `Склад-3` |
| `pitch_grade` | string | Марка пека | Да | `ПЕК-А` |
| `volume_tons` | float | Остаток, тонн | Да | `2500.0` |
| `min_safety_stock_tons` | float | Минимальный запас безопасности, тонн | Нет | `1000.0` |
| `max_capacity_tons` | float | Максимальная вместимость, тонн | Нет | `5000.0` |
| `days_of_stock` | float | Запас в днях (при текущем расходе) | Нет | `12.5` |
| `notes` | string | Примечания | Нет | `Срочно нужно дозакупить` |

---

## 8. Логистика и трекинг (`logistics.csv`)

**Назначение:** Отслеживание статуса поставок, задержки, ETA — для вопросов "где моя партия".

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `purchase_id` | string | Ссылка на закупку | Да | `PUR-2025-001` |
| `ship_date` | date | Дата отгрузки | Нет | `2025-01-20` |
| `current_status` | string | Текущий статус | Да | `in_transit` |
| `eta_date` | date | Ожидаемая дата прибытия | Нет | `2025-02-01` |
| `actual_arrival_date` | date | Фактическая дата прибытия | Нет | `2025-02-03` |
| `transporter` | string | Перевозчик | Нет | `РЖД Логистика` |
| `transport_number` | string | Номер ТТН/ж/д накладной | Нет | `12345678` |
| `deviation_days` | int | Отклонение от плана (дни, + задержка) | Нет | `2` |
| `deviation_reason` | string | Причина отклонения | Нет | `Погода` |
| `notes` | string | Примечания | Нет | `Контроль доставки` |

**Статусы:** `pending` → `shipped` → `in_transit` → `arrived` → `accepted` | `delayed` | `cancelled`

---

## 9. Бюджет на сырьё (`budget_plan.csv`)

**Назначение:** Годовой/квартальный бюджет на закупки пека — для вопросов "сколько сэкономили / переплатили".

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `year` | int | Год | Да | `2025` |
| `quarter` | string | Квартал (Q1-Q4 или NULL для годового) | Нет | `Q1` |
| `category` | string | Категория расхода | Да | `КУП-закупка` |
| `plant` | string | Площадка (или ALL) | Нет | `БААЗ` |
| `planned_volume_tons` | float | Плановый объём, тонн | Нет | `20000` |
| `planned_amount_rub` | float | Плановая сумма, RUB | Да | `880000000` |
| `currency` | string | Валюта бюджета | Нет | `RUB` |
| `notes` | string | Примечания | Нет | `Утверждено советом` |

---

## 10. Формулы цены контрактов (`contract_pricing_formulas.csv`)

**Назначение:** Структура ценообразования по каждому контракту — базовая цена, индексация, премии/скидки, бонусы за объём, штрафы. Для вопросов "как формируется цена" и "что будет если зафиксировать".

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `formula_id` | string | Уникальный ID формулы | Да | `FP-001` |
| `contract_id` | string | Ссылка на контракт | Да | `KC-2025-001` |
| `supplier_id` | string | Ссылка на поставщика | Да | `SUP-001` |
| `formula_type` | string | Тип: fixed / floating / hybrid | Да | `floating` |
| `base_price_component` | string | Тип базовой цены | Да | `фиксированная` / `привязка к котировке` / `базовая + премия` |
| `base_price_value` | float | Базовая цена (число) | Да | `44000` |
| `currency` | string | Валюта | Да | `RUB` |
| `indexation_method` | string | Метод индексации | Нет | `CPI + биржевая котировка` |
| `indexation_index` | string | Индекс для индексации | Нет | `Индекс цен производителей` / `LME алюминий` / `Platts coke` |
| `indexation_frequency` | string | Частота пересмотра | Нет | `ежемесячно` / `ежеквартально` |
| `premium_or_discount` | float | Премия/скидка к базе, % (+ премия, - скидка) | Нет | `-2.5` |
| `premium_pct` | float | Абсолютная премия, % (alternative) | Нет | `0` |
| `volume_discount_threshold_tons` | float | Порог объёма для скидки, тонн | Нет | `1000` |
| `volume_discount_pct` | float | Скидка за объём, % | Нет | `2.0` |
| `penalty_per_day_pct` | float | Штраф за просрочку, % в день | Нет | `0.1` |
| `logistics_included` | string | Логистика включена в цену (да/нет) | Нет | `да` |
| `logistics_cost_per_ton` | float | Стоимость логистики за тонну | Нет | `3500` |
| `currency_hedge` | string | Валютный хедж (да/нет) | Нет | `нет` |
| `valid_from` | date | Дата начала действия формулы | Да | `2025-01-01` |
| `valid_to` | date | Дата окончания действия формулы | Да | `2025-12-31` |
| `is_active` | boolean | Активна ли формула | Да | `true` |
| `notes` | string | Примечания | Нет | `Плавающая формула с привязкой к ИЦП` |

---

## 11. Нефтяной кокс (`petroleum_coke.csv`)

**Назначение:** История закупок нефтяного кокса — второе основное сырьё для производства алюминия. Аналог `purchases`, но для кокса.

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `coke_id` | string | Уникальный ID закупки | Да | `CKE-2025-001` |
| `date` | date | Дата закупки | Да | `2025-06-01` |
| `supplier_id` | string | ID поставщика (ссылка на suppliers) | Да | `SUP-008` |
| `supplier_name` | string | Название поставщика | Да | `ExxonMobil` |
| `coke_type` | string | Тип кокса (sponge/needle/fuel) | Да | `sponge` |
| `volume_tons` | float | Объём, тонн | Да | `1400.0` |
| `price_per_ton` | float | Цена за тонну | Да | `225.00` |
| `currency` | string | Валюта (RUB/USD) | Да | `USD` |
| `sulfur_pct` | float | Сера, % | Нет | `0.55` |
| `ash_content_pct` | float | Зольность, % | Нет | `0.22` |
| `volatile_matter_pct` | float | Летучие вещества, % | Нет | `10.1` |
| `real_density` | float | Истинная плотность, г/см³ | Нет | `2.15` |
| `cte_coefficient` | float | Коэффициент теплового расширения (КТР) | Нет | `2.07` |
| `status` | string | Статус (delivered/in_transit/cancelled/pending) | Да | `delivered` |

**Связи:**
- `petroleum_coke.supplier_id` → FK на `suppliers.supplier_id`
- `petroleum_coke.supplier_name` → JOIN с `suppliers.name`

---

## 12. Цены LME (`lme_prices.csv`)

**Назначение:** Ежедневные котировки алюминия на бирже LME для корреляционного анализа и индексации контрактов.

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `date` | date | Дата котировки | Да | `2025-06-01` |
| `metal` | string | Металл | Да | `aluminum` |
| `contract_month` | string | Контрактный месяц (YYYY-MM) | Да | `2025-06` |
| `price_usd_per_ton` | float | Цена закрытия, USD/тонна | Да | `2450.00` |
| `currency` | string | Валюта | Да | `USD` |
| `exchange` | string | Биржа | Да | `LME` |
| `price_type` | string | Тип цены (settlement/cash/three_month) | Да | `settlement` |
| `volume_tons` | float | Объём торгов, тонн | Нет | `125000.00` |
| `open_interest` | float | Открытый интерес, контракты | Нет | `580000.00` |
| `source` | string | Источник данных | Да | `LME Official` |
| `notes` | string | Примечания | Нет | `—` |

**Связи:**
- `lme_prices.date` → JOIN с `market_prices.date` для корреляции с ценами пека
- `lme_prices.contract_month` → JOIN с `contract_pricing_formulas` для индексации

---

## 13. Журнал инцидентов производства (`production_log.csv`)

**Назначение:** Записи инцидентов/проблем на производстве алюминия для анализа корреляции между качеством сырья и проблемами на линии.

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `incident_id` | string | Уникальный ID инцидента | Да | `PL-2025-001` |
| `date` | date | Дата инцидента | Да | `2025-06-15` |
| `plant` | string | Площадка/завод | Да | `БААЗ` |
| `line` | string | Производственная линия | Нет | `Линия-1` |
| `shift` | string | Смена (дневная/ночная) | Нет | `дневная` |
| `incident_type` | string | Тип инцидента | Да | `зольность_выше_нормы` |
| `severity` | string | Серьёзность (low/medium/high/critical) | Да | `high` |
| `description` | string | Описание инцидента | Да | `Зольность пека 0.35% при норме 0.3%` |
| `root_cause` | string | Предполагаемая причина | Нет | `Поставщик изменил технологию` |
| `ash_content_pct` | float | Зольность пека на момент инцидента (%) | Нет | `0.35` |
| `pitch_grade` | string | Марка пека | Нет | `ПЕК-А` |
| `supplier_name` | string | Поставщик пека | Нет | `РусКокс` |
| `downtime_hours` | float | Простой линии (часы) | Нет | `4.5` |
| `defect_tons` | float | Брак продукции (тонн) | Нет | `12.0` |
| `corrective_action` | string | Принятые меры | Нет | `Остановка линии, промывка печи` |
| `status` | string | Статус (open/resolved/closed) | Да | `resolved` |
| `resolved_date` | date | Дата решения | Нет | `2025-06-16` |
| `notes` | string | Примечания | Нет | `—` |

**Связи:**
- `production_log.date` → JOIN с `quality.analysis_date` для сопоставления качества и инцидентов
- `production_log.plant` → JOIN с `production_plan.plant` для контекста производства
- `production_log.supplier_name` → JOIN с `suppliers.name` для анализа по поставщикам

---

## Связи между датасетами

```
suppliers.supplier_id              ←── purchases.supplier_id
suppliers.supplier_id              ←── contracts.supplier_id
suppliers.supplier_id              ←── contract_pricing_formulas.supplier_id
purchases.purchase_id              ←── quality.purchase_id
purchases.purchase_id              ←── logistics.purchase_id
contracts.contract_id              ←── purchases.contract_id
contracts.contract_id              ←── contract_pricing_formulas.contract_id
purchases.plant                    ←── inventory.plant
purchases.plant                    ←── production_plan.plant
budget_plan.plant                  ←── production_plan.plant
budget_plan.category               ←── purchases (JOIN по типу сырья)
lme_prices.date                    ←── market_prices.date (корреляция пек vs алюминий)
lme_prices.contract_month          ←── contract_pricing_formulas (индексация LME)
production_log.date                ←── quality.analysis_date (корреляция качество vs инциденты)
production_log.plant               ←── production_plan.plant (контекст производства)
production_log.supplier_name       ←── suppliers.name (анализ по поставщикам)
```

---

## 14. Торговые потоки (`global_trade_flows.csv`)

**Назначение:** Международные потоки алюминия, глинозёма и бокситов для анализа рынка и рисков.

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `source_country` | string | Страна-источник | Да | `Россия` |
| `dest_country` | string | Страна назначения | Да | `Китай` |
| `material` | string | Материал (алюминий/глинозём/бокситы) | Да | `алюминий` |
| `volume_tons` | float | Объём, тонн | Да | `1200000` |
| `year` | int | Год | Да | `2024` |

---

## 15. Курсы валют (`exchange_rates.csv`)

**Назначение:** Ежедневные курсы валют для конвертации цен, расчёта экспортного паритета и индексации контрактов.

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `date` | date | Дата курса | Да | `2025-06-01` |
| `currency_pair` | string | Валютная пара | Да | `USD/RUB` |
| `rate` | float | Курс | Да | `106.50` |
| `source` | string | Источник (ЦБ РФ, Reuters) | Да | `ЦБ РФ` |
| `notes` | string | Примечания | Нет | `—` |

---

## 16. Котировки BaanInfo (`baaninfo_prices.csv`)

**Назначение:** Еженедельные котировки пека и кокса от BaanInfo для рыночного сравнения и индексации.

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `date` | date | Дата котировки | Да | `2025-06-15` |
| `product` | string | Продукт (pitch/coke) | Да | `pitch` |
| `grade` | string | Марка/тип | Да | `алюминиевый` |
| `region` | string | Регион | Да | `Россия` |
| `price_usd_per_ton` | float | Цена, USD/тонна | Да | `505.00` |
| `price_rub_per_ton` | float | Цена, RUB/тонна | Нет | `54136.00` |
| `currency` | string | Валюта | Да | `USD` |
| `basis` | string | Базис поставки (CIF/FOB) | Нет | `CIF` |
| `source` | string | Источник | Да | `BaanInfo` |
| `notes` | string | Примечания | Нет | `—` |

---

## 17. Котировки Argus (`argus_prices.csv`)

**Назначение:** Еженедельные котировки пека, кокса и глинозёма от Argus Media для рыночного сравнения.

| Поле | Тип | Описание | Обязательно | Пример |
|---|---|---|---|---|
| `date` | date | Дата котировки | Да | `2025-06-15` |
| `product` | string | Продукт (pitch/coke/alumina) | Да | `pitch` |
| `grade` | string | Марка/тип | Да | `calcined` |
| `region` | string | Регион | Да | `Россия` |
| `price_usd_per_ton` | float | Цена, USD/тонна | Да | `515.00` |
| `price_rub_per_ton` | float | Цена, RUB/тонна | Нет | `55208.00` |
| `currency` | string | Валюта | Да | `USD` |
| `basis` | string | Базис поставки (CIF/FOB) | Нет | `CIF` |
| `assessment` | string | Название оценки Argus | Да | `Argus Coke & Pitch` |
| `source` | string | Источник | Да | `Argus Media` |
| `notes` | string | Примечания | Нет | `—` |

---

## Форматы файлов

### CSV
- Кодировка: UTF-8
- Разделитель: `;` (точка с запятой)
- Десятичный разделитель: `.` (точка)
- Дата: `YYYY-MM-DD`
- Пустые значения: пустая строка (не "N/A", не "-")

### JSON
```json
{
  "dataset": "purchases",
  "records": [
    {
      "purchase_id": "PUR-2025-001",
      "date": "2025-03-15",
      ...
    }
  ]
}
```

### XLSX
- Первый лист — данные (без объединённых ячеек)
- Имена столбцов — в первой строке
- Форматы дат: YYYY-MM-DD или Excel Date

---

## Минимальный набор для MVP

Если не все данные доступны, приоритет:

| Приоритет | Датасет | Минимум |
|---|---|---|
| 1 (критично) | purchases | ≥50 записей за 6+ месяцев |
| 2 (критично) | quality | ≥50 записей (по одному на каждую закупку) |
| 3 (важно) | suppliers | ≥5 поставщиков |
| 4 (желательно) | market_prices | ≥12 записей (ежемесячные котировки) |
| 5 (желательно) | production_plan | ≥6 месяцев |
| 6 (опционально) | contracts | ≥3 контракта |
| **Post-MVP** | | |
| 7 (важно post) | inventory | Ежедневные/недельные остатки |
| 8 (важно post) | logistics | Трекинг поставок |
| 9 (желательно post) | budget_plan | Годовой бюджет |
| 10 (желательно post) | contract_pricing_formulas | Формулы цен по контрактам |
| 11 (желательно post) | petroleum_coke | ≥20 записей за 6+ месяцев |
| **Витрины (IT-отдел)** | | |
| 12 (важно) | lme_prices | ≥500 записей за 2+ года (Greenplum) |
| 13 (важно) | production_log | ≥250 записей за 1+ год (Greenplum) |
| 14 (опционально) | global_trade_flows | ≥15 записей за 2+ года |
| 15 (важно) | exchange_rates | ≥500 записей за 2+ года (ежедневные курсы) |
| 16 (желательно) | baaninfo_prices | ≥50 записей за 2+ года (еженедельные котировки) |
| 17 (желательно) | argus_prices | ≥50 записей за 2+ года (еженедельные котировки) |
