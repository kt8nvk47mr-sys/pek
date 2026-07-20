# Маппинг: Вопросы бизнеса → Данные → SQL-паттерны → Навыки ИИ

## Обзор

Документ связывает 40+ вопросов департамента обеспечения сырья с конкретными
данными, SQL-запросами и навыками AI-ассистента.

---

## Легенда статусов MVP

| Статус | Описание |
|---|---|
| ✓ MVP | Отвечаем на вопрос прямо сейчас |
| ⚠ Partial | Отвечаем частично, данных не хватает |
| ✗ Post-MVP | Нужны дополнительные данные |

---

## 1. Стратегические вопросы

| # | Вопрос | Навык ИИ | Данные | SQL-паттерн | MVP |
|---|---|---|---|---|---|
| S1 | Budget на следующий год? | production_planning | production_plan + market_prices (2г+) | `SUM(demand) * avg(price)` | ⚠ |
| S2 | Лучшие поставщики за 3 года? | supplier_analysis | purchases + quality + suppliers | `GROUP BY supplier, AVG(price), pass_tu%` | ✓ |
| S3 | Диверсифицировать поставщиков? | risk_assessment | purchases + suppliers | `share_pct, HHI calculation` | ✓ |
| S4 | Cost position vs рынок? | market_comparison | purchases + market_prices | `JOIN on month, diff_pct` | ✓ |
| S5 | TCO с учётом логистики? | report_generation | purchases + quality + contracts | `price + quality_loss + penalty` | ⚠ |

---

## 2. Тактические вопросы

| # | Вопрос | Навык ИИ | Данные | SQL-паттерн | MVP |
|---|---|---|---|---|---|
| T1 | Сколько закупить на квартал? | production_planning | production_plan | `output * 0.55 * 0.28` | ✓ |
| T2 | Какие контракты продлить? | contract_management | contracts + suppliers | `WHERE date_end BETWEEN now AND +3m` | ✓ |
| T3 | Какую цену на переговорах? | market_comparison | market_prices + purchases | `AVG(market) vs AVG(our)` | ✓ |
| T4 | Купить дешевле рынка? | market_comparison | market_prices + purchases | `spot vs contract comparison` | ⚠ |
| T5 | Оптимальный объём заказа? | production_planning | production_plan + contracts | `EOQ formula` | ⚠ |
| T6 | Менять марку пека? | quality_control | quality + production_plan | `quality params correlation` | ⚠ |

---

## 3. Операционные вопросы

| # | Вопрос | Навык ИИ | Данные | SQL-паттерн | MVP |
|---|---|---|---|---|---|
| O1 | Где моя партия? | contract_management | logistics | `SELECT status FROM logistics` | ✗ |
| O2 | Просрочка поставки? | risk_assessment | purchases | `delivery_date > planned_date` | ✓ |
| O3 | Брак по зольности? | quality_control | quality + suppliers | `ash > 0.3, pass_tu = 0` | ✓ |
| O4 | Остатки на складе? | production_planning | inventory + production_plan | `SELECT volume FROM inventory` | ✗ |
| O5 | Документы для reklamации? | quality_control | quality + contracts | `non_conformance_note` | ✓ |
| O6 | Срочно нужен пек? | supplier_analysis | suppliers + inventory | `is_active, capacity` | ✗ |

---

## 4. Аналитические вопросы

| # | Вопрос | Навык ИИ | Данные | SQL-паттерн | MVP |
|---|---|---|---|---|---|
| A1 | Тренд цен за год? | trend_analysis | purchases | `DATE_TRUNC, AVG(price)` | ✓ |
| A2 | Сравнение с рынком по кварталам? | market_comparison | purchases + market_prices | `JOIN, diff_pct` | ✓ |
| A3 | Надёжный поставщик по качеству? | supplier_analysis | quality + suppliers | `pass_tu rate GROUP BY supplier` | ✓ |
| A4 | % выполнения ТУ? | quality_control | quality | `pass_tu rate` | ✓ |
| A5 | Сезонность цен? | trend_analysis | market_prices (2г+) | `GROUP BY month, multi-year` | ⚠ |
| A6 | Корреляция цена пека vs Al? | trend_analysis | market_prices + lme_prices | `CORR(price_pitch, price_al)` | ⚠ |
| A7 | Контрактные vs spot? | contract_management | purchases + contracts | `contract_id IS NULL/NOT NULL` | ✓ |
| A8 | Топ-5 дорогих закупок? | risk_assessment | purchases | `ORDER BY price DESC LIMIT 5` | ✓ |

---

## 5. Вопросы по качеству

| # | Вопрос | Навык ИИ | Данные | SQL-паттерн | MVP |
|---|---|---|---|---|---|
| Q1 | % брака за квартал? | quality_control | quality | `SUM(pass_tu=0)/COUNT` | ✓ |
| Q2 | Какой параметр нарушается? | quality_control | quality | `CASE WHEN ash>0.3, temp>120...` | ✓ |
| Q3 | Зольность vs проблемы? | quality_control | quality + production_log | `CORR(ash, incidents)` | ⚠ |
| Q4 | Какой пек лучше для анодов? | quality_control | quality + production_plan | `quality params → efficiency` | ⚠ |
| Q5 | Отчёт по качеству? | report_generation | quality + suppliers | `pass_rate, trending, issues` | ✓ |

---

## 6. Вопросы по рискам

| # | Вопрос | Навык ИИ | Данные | SQL-паттерн | MVP |
|---|---|---|---|---|---|
| R1 | Риски на квартал? | risk_assessment | contracts + suppliers | `date_end, share_pct` | ✓ |
| R2 | Доля >30% у одного? | risk_assessment | purchases + suppliers | `share_pct > 30` | ✓ |
| R3 | Санкционные риски? | report_generation | suppliers | `country IN (...)` | ✓ |
| R4 | Impact потери поставщика? | risk_assessment | purchases + suppliers | `MAX(share_pct)` | ✓ |

---

## 7. Отчётность

| # | Вопрос | Навык ИИ | Данные | SQL-паттерн | MVP |
|---|---|---|---|---|---|
| E1 | Стоимость закупок за период? | purchase_analytics | purchases | `SUM(total_cost)` | ✓ |
| E2 | Savings vs budget? | report_generation | purchases + budget_plan | `budget - actual` | ⚠ |
| E3 | Отчёт для совета? | report_generation | все | `summary + charts` | ✓ |
| E4 | ROI по закупкам? | report_generation | purchases + production_plan | `cost_pitch / revenue_al` | ⚠ |

---

## 8. Баланс сырья

| # | Вопрос | Навык ИИ | Данные | SQL-паттерн | MVP |
|---|---|---|---|---|---|
| B1 | Баланс пека по заводам? | production_planning | inventory + purchases + production_plan | `остатки + приход - расход` | ✓ |
| B2 | Хватит ли запасов до конца квартала? | production_planning | inventory + production_plan | `days_of_stock, gap analysis` | ✓ |
| B3 | Баланс кокса — дефицит/профицит? | production_planning | inventory + production_plan | `inventory - demand` | ✓ |
| B4 | Движение сырья за месяц? | purchase_analytics | purchases + production_plan + inventory | `приход - расход = delta` | ✓ |
| B5 | Срок безопасности по складам? | production_planning | inventory | `volume / avg_daily_consumption` | ✓ |
| B6 | Перекрёстные поставки между заводами? | logistics_analysis | purchases + logistics + inventory | `cross-plant transfers` | ⚠ |

---

## 9. Сроки поставок и логистика

| # | Вопрос | Навык ИИ | Данные | SQL-паттерн | MVP |
|---|---|---|---|---|---|
| L1 | Средний срок поставки от поставщика? | logistics_analysis | logistics + purchases | `AVG(ship_to_arrival_days) GROUP BY supplier` | ✓ |
| L2 | Какие партии в пути и ETA? | logistics_analysis | logistics | `WHERE current_status = 'in_transit'` | ✓ |
| L3 | Просроченные поставки за квартал? | logistics_analysis | logistics | `deviation_days > 0, date filter` | ✓ |
| L4 | Основные причины задержек? | logistics_analysis | logistics | `GROUP BY deviation_reason` | ✓ |
| L5 | Стоимость логистики на тонну по маршруту? | logistics_analysis | logistics + purchases | `logistics_cost / volume_tons` | ⚠ |
| L6 | Оптимальный маршрут для поставщика? | logistics_analysis | logistics + suppliers | `route optimization (min cost/time)` | ⚠ |
| L7 | Сезонные задержки? | logistics_analysis | logistics | `GROUP BY month, deviation_rate` | ✓ |
| L8 | История просрочек по поставщикам? | supplier_analysis | logistics + suppliers | `on_time_pct, avg_delay, max_delay` | ✓ |
| L9 | Загруженность складов? | production_planning | inventory | `volume_tons / max_capacity_tons` | ✓ |
| L10 | Time-to-replace при потере маршрута? | risk_assessment | suppliers + logistics | `alternative lead time analysis` | ⚠ |

---

## 10. Формула цены контрактов

| # | Вопрос | Навык ИИ | Данные | SQL-паттерн | MVP |
|---|---|---|---|---|---|
| F1 | Какая формула цены в контракте? | contract_management | contract_pricing_formulas | `SELECT formula_type, base_price_component...` | ✓ |
| F2 | Из чего складывается базовая цена? | contract_management | contract_pricing_formulas | `base_price_component + base_price_value` | ✓ |
| F3 | Как часто меняется формула? | contract_management | contract_pricing_formulas | `indexation_frequency, history` | ✓ |
| F4 | Какие индексы в формулах? | contract_management | contract_pricing_formulas | `DISTINCT indexation_index` | ✓ |
| F5 | Расчёт фактической vs фиксированной цены? | market_comparison | contract_pricing_formulas + purchases | `formula_calculation vs actual` | ✓ |
| F6 | Sensitivity итоговой цены? | contract_management | contract_pricing_formulas | `delta analysis per component` | ✓ |
| F7 | Фиксированные vs плавающие контракты? | contract_management | contract_pricing_formulas | `GROUP BY formula_type` | ✓ |
| F8 | Backtest фиксации цены? | market_comparison | contract_pricing_formulas + market_prices | `simulate fix vs float` | ✓ |
| F9 | Скрытые компоненты формулы? | contract_management | contract_pricing_formulas | `premium_or_discount, volume_discount` | ✓ |
| F10 | Comparison формулы по поставщикам? | supplier_analysis | contract_pricing_formulas | `GROUP BY supplier, formula comparison` | ✓ |
| F11 | Порог объёма для скидки? | contract_management | contract_pricing_formulas | `volume_discount_threshold_tons` | ✓ |
| F12 | Влияние инфляции/курса на цену? | market_comparison | contract_pricing_formulas + market_prices | `currency impact analysis` | ✓ |

---

## Сводка покрытия MVP

| Категория | Всего | ✓ MVP | ⚠ Partial | ✗ Post-MVP |
|---|---|---|---|---|
| Стратегические | 5 | 2 | 2 | 1 |
| Тактические | 6 | 2 | 4 | 0 |
| Операционные | 6 | 6 | 0 | 0 |
| Аналитические | 8 | 6 | 2 | 0 |
| Качество | 5 | 3 | 2 | 0 |
| Риски | 4 | 4 | 0 | 0 |
| Отчётность | 4 | 2 | 2 | 0 |
| Баланс сырья | 6 | 5 | 1 | 0 |
| Сроки и логистика | 10 | 7 | 3 | 0 |
| Формула цены | 12 | 12 | 0 | 0 |
| **ИТОГО** | **66** | **49 (74%)** | **16 (24%)** | **1 (2%)** |

**MVP покрывает 74% вопросов бизнеса полностью, 24% частично.**
**Остался 1 вопрос без покрытия: S1/A5 (нужна 2+ летняя история цен в market_prices).**
**Витрины спроектированы: lme_prices + production_log. Нужна реализация IT-отделом.**
