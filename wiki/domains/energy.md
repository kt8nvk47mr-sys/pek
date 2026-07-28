---
title: Энергоресурсы
type: domain
created: 2026-07-28
updated: 2026-07-28
sources:
  - wiki/domains/aluminum-production.md
  - wiki/domains/procurement.md
tags: [энергия, электричество, газ, нефтепродукты, уголь, энергоснабжение, контракты]
---

# Энергоресурсы

## Миссия домена

Обеспечить бесперебойное и экономически эффективное энергоснабжение алюминиевого производства. Энергия — крупнейшая статья расходов (до 40% себестоимости Al), поэтому управление энергоресурсами strategically.

## Роль в производстве

Производство 1 тонны алюминия требует:
- **Электроэнергия:** 13,500–14,500 кВт·ч (электролиз — основной потребитель)
- **Природный газ:** подогрев электролизёров, кальцинация глинозёма
- **Нефтепродукты:** анодная нефть (binding agent), смазочные материалы
- **Уголь:** энергетический уголь для ТЭЦ (в некоторых регионах)

См. [[domains/aluminum-production]] для полного цикла.

## Таблицы данных

### energy_contracts

Контракты на поставку энергоресурсов (электричество, газ, уголь).

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | INTEGER PK | Идентификатор контракта |
| contract_number | TEXT | Номер контракта |
| energy_type | TEXT | Тип: electricity, gas, coal, oil |
| supplier_id | INTEGER FK | Поставщик ([[domains/suppliers]]) |
| volume | REAL | Объём (кВт·ч, м³, тонн) |
| unit_price | REAL | Цена за единицу |
| total_cost | REAL | Общая стоимость |
| start_date | DATE | Дата начала |
| end_date | DATE | Дата окончания |
| status | TEXT | active, expired, terminated |
| delivery_terms | TEXT | Условия поставки |
| penalty_clause | TEXT | Штрафные санкции |

### energy_consumption

Потребление энергоресурсов по подразделениям и периодам.

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | INTEGER PK | Идентификатор записи |
| period | DATE | Период (месяц) |
| department | TEXT | Подразделение (electrolysis, anode, calcination) |
| energy_type | TEXT | Тип энергоресурса |
| planned_volume | REAL | Плановое потребление |
| actual_volume | REAL | Фактическое потребление |
| cost | REAL | Стоимость |
| deviation | REAL | Отклонение от плана (%) |
| comment | TEXT | Комментарий |

### gas_contracts

Специализированные контракты на природный газ.

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | INTEGER PK | Идентификатор |
| contract_number | TEXT | Номер контракта |
| supplier_id | INTEGER FK | Поставщик газа |
| volume_m3 | REAL | Объём в м³ |
| price_per_m3 | REAL | Цена за м³ |
| delivery_point | TEXT | Точка поставки |
| pressure | TEXT | Давление (high, medium, low) |
| start_date | DATE | Начало |
| end_date | DATE | Окончание |
| status | TEXT | active, expired |

### oil_products

Нефтепродукты для производства (анодная нефть, смазки).

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | INTEGER PK | Идентификатор |
| product_type | TEXT | Тип: anode_oil, lubricant, hydraulic |
| supplier_id | INTEGER FK | Поставщик |
| volume_tonnes | REAL | Объём в тоннах |
| price_per_ton | REAL | Цена за тонну |
| quality_grade | TEXT | Марка/сорт |
| delivery_date | DATE | Дата поставки |
| storage_location | TEXT | Место хранения |

### coal

Энергетический уголь для ТЭЦ.

| Колонка | Тип | Описание |
|---------|-----|----------|
| id | INTEGER PK | Идентификатор |
| supplier_id | INTEGER FK | Поставщик |
| coal_type | TEXT | Тип: thermal, coking |
| grade | TEXT | Марка (Д, Г, СС, Т) |
| volume_tonnes | REAL | Объём в тоннах |
| price_per_ton | REAL | Цена за тонну |
| ash_content | REAL | Зольность (%) |
| calorific_value | REAL | Теплота сгорания (ккал/кг) |
| delivery_date | DATE | Дата поставки |

## Связи с другими доменами

### procurement (закупки)

Энергоресурсы закупаются через единый процесс [[domains/procurement]]:
- Стратегические контракты (1-3 года) на электричество и газ
- Тактические закупки на нефтепродукты и уголь
- Операционное управление поставками

### suppliers (поставщики)

Поставщики энергоресурсов включены в [[domains/suppliers]]:
- Энергосбытовые компании
- Газоснабжающие организации
- Угольные компании
- Нефтеперерабатывающие заводы

### pricing (ценообразование)

Стоимость энергоресурсов влияет на [[domains/pricing]]:
- Электроэнергия — 40% себестоимости Al
- Газ — 10-15% себестоимости
- Уголь — 5-8% (в регионах с ТЭЦ)

### budget (бюджет)

Энергоресурсы — крупнейшая статья в [[domains/budget]]:
- План потребления по месяцам
- Фактические расходы vs бюджет
- KPI: снижение удельного расхода энергии

## Агент energik

### Назначение

Агент `energik` специализируется на управлении энергоресурсами:

1. **Анализ потребления**
   - Мониторинг удельного расхода энергии (кВт·ч/т Al)
   - Выявление аномалий в потреблении
   - Сравнение с отраслевыми benchmarks

2. **Оптимизация закупок**
   - Анализ цен на энергоресурсы
   - Прогнозирование цен (сезонность, тренды)
   - Рекомендации по таймингу закупок

3. **Управление контрактами**
   - Контроль сроков действия контрактов
   - Уведомления о необходимости продления
   - Анализ условий (цена, объём, штрафы)

4. **Отчётность**
   - Ежемесячный отчёт по потреблению
   - KPI: удельный расход, стоимость, отклонения
   - Рекомендации по снижению энергозатрат

### SQL-паттерны

```sql
-- Потребление электроэнергии по месяцам
SELECT
    period,
    SUM(actual_volume) as total_kwh,
    SUM(cost) as total_cost,
    AVG(deviation) as avg_deviation
FROM energy_consumption
WHERE energy_type = 'electricity'
GROUP BY period
ORDER BY period DESC;

-- Активные контракты на газ
SELECT
    ec.contract_number,
    s.name as supplier,
    ec.volume_m3,
    ec.price_per_m3,
    ec.end_date
FROM gas_contracts ec
JOIN suppliers s ON ec.supplier_id = s.id
WHERE ec.status = 'active'
ORDER BY ec.end_date;

-- Сравнение план/факт по энергоресурсам
SELECT
    energy_type,
    SUM(planned_volume) as planned,
    SUM(actual_volume) as actual,
    ROUND((SUM(actual_volume) - SUM(planned_volume)) / SUM(planned_volume) * 100, 2) as deviation_pct
FROM energy_consumption
WHERE period >= date('now', '-6 months')
GROUP BY energy_type;
```

## KPI

| KPI | Формула | Цель |
|-----|---------|------|
| Удельный расход электроэнергии | кВт·ч / т Al | ≤ 14,000 |
| Стоимость энергии на тонну Al | Энергозатраты / Объём Al | ≤ рыночная |
| Выполнение контрактных объёмов | Факт / Контракт | ≥ 95% |
| Отклонение от плана потребления | (Факт - План) / План | ≤ 5% |
| Количество активных контрактов | COUNT(active) | ≥ 3 по типу |

## Связи с другими страницами

- [[domains/aluminum-production]] — Энергоёмкость производства
- [[domains/procurement]] — Процесс закупок энергоресурсов
- [[domains/suppliers]] — Поставщики энергоресурсов
- [[domains/pricing]] — Влияние энергозатрат на цены
- [[domains/budget]] — Бюджет на энергоресурсы
- [[domains/risks]] — Риски энергоснабжения
- [[domains/logistics]] — Логистика энергоресурсов
