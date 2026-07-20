# Типовые SQL-паттерны для аналитики закупок

## Общие правила

1. **Фильтрация по статусу:** Всегда добавлять `WHERE status = 'delivered'` для анализа фактапоставок
2. **Временные группировки:** Использовать `DATE_TRUNC('month', date)` или `strftime('%Y-%m', date)`
3. **Валюты:** Не смешивать RUB и USD в одной агрегации без конвертации
4. **Единицы:** Всегда указывать единицы измерения в ответе
5. **Округление:** Использовать `ROUND(value, N)` для читаемости

---

## 1. Агрегация (SUM, AVG, COUNT)

### Суммарные метрики за период
```sql
SELECT
    COUNT(*) AS total_purchases,
    SUM(volume_tons) AS total_volume_tons,
    SUM(total_cost) AS total_cost,
    ROUND(AVG(price_per_ton), 0) AS avg_price_per_ton
FROM purchases
WHERE date >= '2025-01-01' AND date < '2025-04-01'
  AND status = 'delivered'
```

### Средняя цена по месяцам
```sql
SELECT
    strftime('%Y-%m', date) AS month,
    ROUND(AVG(price_per_ton), 0) AS avg_price,
    COUNT(*) AS purchases_count
FROM purchases
WHERE status = 'delivered' AND currency = 'RUB'
GROUP BY month
ORDER BY month
```

---

## 2. Тренды (временные ряды)

### Тренд цен за 6 месяцев
```sql
SELECT
    strftime('%Y-%m', date) AS month,
    ROUND(AVG(price_per_ton), 0) AS avg_price,
    MIN(price_per_ton) AS min_price,
    MAX(price_per_ton) AS max_price
FROM purchases
WHERE date >= DATE('now', '-6 months')
  AND status = 'delivered'
  AND currency = 'RUB'
GROUP BY month
ORDER BY month
```

### Тренд объёмов по кварталам
```sql
SELECT
    CASE
        WHEN strftime('%m', date) IN ('01','02','03') THEN 'Q1'
        WHEN strftime('%m', date) IN ('04','05','06') THEN 'Q2'
        WHEN strftime('%m', date) IN ('07','08','09') THEN 'Q3'
        ELSE 'Q4'
    END AS quarter,
    strftime('%Y', date) AS year,
    SUM(volume_tons) AS total_volume,
    ROUND(AVG(price_per_ton), 0) AS avg_price
FROM purchases
WHERE status = 'delivered'
GROUP BY year, quarter
ORDER BY year, quarter
```

---

## 3. Сравнение (JOIN двух таблиц)

### Наши цены vs рыночные
```sql
SELECT
    strftime('%Y-%m', p.date) AS month,
    ROUND(AVG(p.price_per_ton), 0) AS our_price,
    ROUND(AVG(mp.price_rub_per_ton), 0) AS market_price,
    ROUND(AVG(p.price_per_ton) - AVG(mp.price_rub_per_ton), 0) AS diff_rub,
    ROUND(
        (AVG(p.price_per_ton) - AVG(mp.price_rub_per_ton))
        / AVG(mp.price_rub_per_ton) * 100, 1
    ) AS diff_pct
FROM purchases p
LEFT JOIN market_prices mp
    ON strftime('%Y-%m', p.date) = strftime('%Y-%m', mp.date)
    AND mp.region = 'Россия'
WHERE p.status = 'delivered' AND p.currency = 'RUB'
GROUP BY month
ORDER BY month
```

### Качество по поставщикам
```sql
SELECT
    p.supplier_name,
    COUNT(*) AS total_deliveries,
    SUM(CASE WHEN q.pass_tu = 1 THEN 1 ELSE 0 END) AS passed,
    ROUND(
        SUM(CASE WHEN q.pass_tu = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1
    ) AS pass_rate_pct
FROM purchases p
JOIN quality q ON p.purchase_id = q.purchase_id
WHERE p.status = 'delivered'
GROUP BY p.supplier_name
ORDER BY pass_rate_pct DESC
```

---

## 4. Доли (CASE WHEN, window functions)

### Доля поставщиков по объёму
```sql
SELECT
    supplier_name,
    SUM(volume_tons) AS volume,
    ROUND(
        SUM(volume_tons) * 100.0 / SUM(SUM(volume_tons)) OVER(), 1
    ) AS share_pct
FROM purchases
WHERE status = 'delivered'
GROUP BY supplier_name
ORDER BY volume DESC
```

### Процент контрактных vs спотовых закупок
```sql
SELECT
    CASE
        WHEN contract_id IS NOT NULL THEN 'Контракт'
        ELSE 'Спот'
    END AS purchase_type,
    COUNT(*) AS count,
    SUM(volume_tons) AS volume,
    ROUND(SUM(volume_tons) * 100.0 / SUM(SUM(volume_tons)) OVER(), 1) AS share_pct
FROM purchases
WHERE status = 'delivered'
GROUP BY purchase_type
```

---

## 5. Рейтинги (ORDER BY + LIMIT)

### Топ поставщиков по объёму
```sql
SELECT
    supplier_name,
    COUNT(*) AS deliveries,
    SUM(volume_tons) AS total_volume,
    ROUND(AVG(price_per_ton), 0) AS avg_price
FROM purchases
WHERE status = 'delivered'
GROUP BY supplier_name
ORDER BY total_volume DESC
LIMIT 5
```

### Топ-5 самых дорогих закупок
```sql
SELECT
    purchase_id,
    supplier_name,
    date,
    volume_tons,
    price_per_ton,
    currency
FROM purchases
WHERE status = 'delivered'
ORDER BY price_per_ton DESC
LIMIT 5
```

---

## 6. Прогноз (production_plan × коэффициент)

### Потребность в пеке на следующий квартал
```sql
SELECT
    SUM(aluminum_output_tons) AS total_aluminum_tons,
    ROUND(SUM(aluminum_output_tons) * 0.55 * 0.28, 0) AS pitch_demand_tons,
    ROUND(SUM(aluminum_output_tons) * 0.55 * 0.72, 0) AS coke_demand_tons
FROM production_plan
WHERE month >= DATE('now', 'start of month')
  AND month < DATE('now', 'start of month', '+3 months')
```

---

## 7. Риски (концентрация, задержки)

### Концентрация поставщиков (HHI)
```sql
WITH supplier_shares AS (
    SELECT
        supplier_name,
        SUM(volume_tons) * 100.0 / (SELECT SUM(volume_tons) FROM purchases WHERE status = 'delivered') AS share_pct
    FROM purchases
    WHERE status = 'delivered'
    GROUP BY supplier_name
)
SELECT
    ROUND(SUM(share_pct * share_pct), 0) AS hhi,
    CASE
        WHEN SUM(share_pct * share_pct) < 1500 THEN 'Низкая концентрация'
        WHEN SUM(share_pct * share_pct) < 2500 THEN 'Средняя концентрация'
        ELSE 'Высокая концентрация'
    END AS concentration_level
FROM supplier_shares
```

### Просроченные поставки
```sql
SELECT
    purchase_id,
    supplier_name,
    planned_delivery_date,
    delivery_date,
    CAST((julianday(delivery_date) - julianday(planned_delivery_date)) AS INTEGER) AS delay_days
FROM purchases
WHERE delivery_date > planned_delivery_date
  AND status = 'delivered'
ORDER BY delay_days DESC
```

---

## 8. Качество (нарушения ТУ)

### Параметры, которые чаще всего нарушаются
```sql
SELECT
    SUM(CASE WHEN ash_content_pct > 0.3 THEN 1 ELSE 0 END) AS ash_violations,
    SUM(CASE WHEN softening_temp_c < 80 OR softening_temp_c > 120 THEN 1 ELSE 0 END) AS temp_violations,
    SUM(CASE WHEN carbon_content_pct < 25 OR carbon_content_pct > 30 THEN 1 ELSE 0 END) AS carbon_violations
FROM quality
WHERE purchase_id IN (SELECT purchase_id FROM purchases WHERE status = 'delivered')
```

---

## 9. Inventory (остатки)

### Текущие остатки по складам
```sql
SELECT
    plant,
    warehouse,
    material_type,
    SUM(volume_tons) AS total_stock,
    MIN(min_safety_stock_tons) AS safety_stock,
    CASE
        WHEN SUM(volume_tons) < MIN(min_safety_stock_tons) THEN 'НИЖЕ Safety Stock'
        ELSE 'Норма'
    END AS status
FROM inventory
WHERE date = (SELECT MAX(date) FROM inventory)
GROUP BY plant, warehouse, material_type
```

### Прогноз: хватит ли до следующей поставки
```sql
SELECT
    i.plant,
    i.material_type,
    SUM(i.volume_tons) AS current_stock,
    AVG(pp.actual_pitch_consumed_tons / 30) AS daily_consumption,
    ROUND(SUM(i.volume_tons) / (AVG(pp.actual_pitch_consumed_tons / 30)), 1) AS days_of_stock
FROM inventory i
JOIN production_plan pp ON i.plant = pp.plant
WHERE i.date = (SELECT MAX(date) FROM inventory)
GROUP BY i.plant, i.material_type
```

---

## 10. Экспортный паритет

### Расчёт экспортного паритета для поставщика
```sql
SELECT
    p.supplier_name,
    p.price_per_ton AS domestic_price,
    COALESCE(l.logistics_cost_per_ton, 0) AS logistics_to_port,
    COALESCE(l.port_charges_per_ton, 0) AS port_charges,
    COALESCE(l.insurance_per_ton, 0) AS insurance,
    ROUND(p.price_per_ton
        + COALESCE(l.logistics_cost_per_ton, 0)
        + COALESCE(l.port_charges_per_ton, 0)
        + COALESCE(l.insurance_per_ton, 0), 2) AS export_parity
FROM purchases p
LEFT JOIN logistics_costs l ON p.supplier_name = l.supplier_name
WHERE p.status = 'delivered'
GROUP BY p.supplier_name
```

---

## 11. Нетбэк

### Расчёт нетбэка (selling price - all costs)
```sql
SELECT
    p.supplier_name,
    p.price_per_ton AS purchase_price,
    mp.price_usd_per_mt AS selling_price_usd,
    ROUND(mp.price_usd_per_mt * 85 - p.price_per_ton, 2) AS netback_rub,
    ROUND((mp.price_usd_per_mt * 85 - p.price_per_ton) / p.price_per_ton * 100, 1) AS netback_margin_pct
FROM purchases p
JOIN market_prices mp ON strftime('%Y-%m', p.date) = strftime('%Y-%m', mp.date)
WHERE p.status = 'delivered' AND mp.region = 'Китай'
```
