---
title: Спецификация витрины LME Prices
type: spec
created: 2026-07-18
updated: 2026-07-18
sources:
  - data/DATA_SPEC.md
tags: [data, spec, lme, prices, greenplum, datamart]
---

# Спецификация витрины LME Prices

## Назначение

Витрина хранит ежедневные котировки алюминия на бирже LME (London Metal Exchange) для:
- Корреляционного анализа "цена пека vs цена алюминия" (вопрос A6)
- Индексации контрактных формул (floating/hybrid, привязка к LME)
- Расчёта экспортного паритета и нетбэка

## Источник данных

Greenplum → выгрузка по расписанию (1 раз в день, после закрытия торгов LME).

## Структура витрины

### Таблица: `lme_prices`

| Поле | Тип | Описание | Обязательно | Пример |
|------|-----|----------|-------------|--------|
| `date` | DATE | Дата котировки | Да | `2025-06-01` |
| `metal` | VARCHAR(50) | Металл | Да | `aluminum` |
| `contract_month` | VARCHAR(10) | Контрактный месяц (YYYY-MM) | Да | `2025-06` |
| `price_usd_per_ton` | DECIMAL(10,2) | Цена закрытия, USD/тонна | Да | `2450.00` |
| `currency` | VARCHAR(3) | Валюта | Да | `USD` |
| `exchange` | VARCHAR(20) | Биржа | Да | `LME` |
| `price_type` | VARCHAR(20) | Тип цены (settlement/cash/three_month) | Да | `settlement` |
| `volume_tons` | DECIMAL(12,2) | Объём торгов, тонн | Нет | `125000.00` |
| `open_interest` | DECIMAL(12,2) | Открытый интерес, контракты | Нет | `580000.00` |
| `source` | VARCHAR(50) | Источник данных | Да | `LME Official` |
| `notes` | TEXT | Примечания | Нет | `—` |

### Связи

- `lme_prices.metal = 'aluminum'` → фильтр только алюминий
- `lme_prices.date` → JOIN с `market_prices.date` для корреляции с ценами пека
- `lme_prices.contract_month` → JOIN с `contract_pricing_formulas.indexation_index = 'LME алюминий'` для индексации

### Индексы

```sql
CREATE INDEX idx_lme_prices_date ON lme_prices(date);
CREATE INDEX idx_lme_prices_metal_date ON lme_prices(metal, date);
CREATE INDEX idx_lme_prices_contract ON lme_prices(contract_month);
```

## Периодичность обновления

- **Ежедневно**: после закрытия торгов LME (19:00 UTC / 22:00 МСК)
- **Историческая выгрузка**: минимум 2 года (24 месяца) для анализа сезонности

## Пример SQL-запроса

### Корреляция цена пека vs LME алюминий

```sql
SELECT
    strftime('%Y-%m', p.date) AS month,
    ROUND(AVG(p.price_per_ton), 0) AS avg_price_pitch_rub,
    ROUND(AVG(l.price_usd_per_ton), 0) AS avg_price_aluminum_usd,
    COUNT(*) AS data_points
FROM purchases p
JOIN market_prices mp ON strftime('%Y-%m', p.date) = strftime('%Y-%m', mp.date)
JOIN lme_prices l ON strftime('%Y-%m', p.date) = strftime('%Y-%m', l.date)
WHERE p.status = 'delivered'
  AND l.metal = 'aluminum'
  AND l.price_type = 'settlement'
GROUP BY month
ORDER BY month
```

### Индексация по LME для контракта

```sql
SELECT
    f.formula_id,
    f.contract_id,
    f.base_price_value,
    f.indexation_index,
    l.price_usd_per_ton AS current_lme_price,
    f.base_price_value * (l.price_usd_per_ton / l_base.price_usd_per_ton) AS indexed_price
FROM contract_pricing_formulas f
JOIN lme_prices l ON l.metal = 'aluminum' AND l.price_type = 'settlement'
    AND l.date = (SELECT MAX(date) FROM lme_prices WHERE metal = 'aluminum')
JOIN lme_prices l_base ON l_base.metal = 'aluminum' AND l_base.price_type = 'settlement'
    AND l_base.date = f.valid_from
WHERE f.is_active = 1
  AND f.indexation_index LIKE '%LME%'
```

## Требования к IT-отделу

1. **Создать витрину** `lme_prices` в Greenplum по структуре выше
2. **Настроить ежедневную загрузку** из источника LME (API или файл)
3. **Выгрузить историю** за 2+ года (минимум 500 записей)
4. **Экспорт в SQLite**: скрипт выгрузки из Greenplum → CSV → загрузка в `pitch_bi.db`
