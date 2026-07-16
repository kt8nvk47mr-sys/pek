---
title: Pricing Engine — формулы и расчёты
type: code
created: 2026-07-16
updated: 2026-07-16
sources:
  - backend/services/pricing_service.py
  - backend/tests/test_pricing_service.py
tags: [pricing, формулы, расчёт, sensitivity, backtest, тесты]
---

# Pricing Engine — формулы и расчёты

## Назначение

`backend/services/pricing_service.py` — движок ценообразования контрактов. Вычисляет итоговую цену за тонну по формуле с компонентами.

## Формула расчёта

```
final_price = base_price + indexation + premium_discount − volume_discount + logistics
```

### Последовательность вычислений

| # | Компонент | Формула | Условие |
|---|-----------|---------|---------|
| 1 | **base_price** | Из формулы как есть | Всегда |
| 2 | **indexation** | CPI / FX / Commodity | Только floating/hybrid |
| 3 | **premium_discount** | `base × premium_pct / 100` | Если задан |
| 4 | **volume_discount** | `(base + indexation + premium) × discount_pct / 100` | Если volume ≥ threshold |
| 5 | **logistics** | `logistics_cost_per_ton` | Если logistics_included = False |
| 6 | **penalty_per_day** | `base × penalty_per_day_pct / 100` | Не включается в final_price |

### Индексация

| Тип | Формула | Применяется к |
|-----|---------|--------------|
| CPI | `base × (cpi_current / cpi_base − 1)` | Все валюты |
| FX | `base × (usd_rub / usd_rub_base − 1)` | Только USD |
| Commodity/LME | `base × (commodity_current / commodity_base − 1)` | Все |

ВАЖНО: FX-индексация **не применяется** к RUB-формулам (защита в коде).

## Dataclasses

| Класс | Назначение |
|-------|-----------|
| `FormulaComponent` | Один компонент цены (name, value, unit, description) |
| `PricingFormula` | Полная формула (type, base_price, indexation, premium, volume, logistics, penalty) |
| `PriceCalculation` | Результат расчёта: final_price, total_cost, breakdown[], components[] |
| `SensitivityResult` | Sensitivity: items[] (parameter, original, varied, price_change, pct_change) |
| `BacktestResult` | Backtest: months[], avg_savings, formula_avg, market_avg |

## Типы формул

| Тип | Индексация | Пример |
|-----|-----------|--------|
| **fixed** | Не применяется | 50,000 RUB/т |
| **floating** | Применяется | 600 USD/т + FX-индексация |
| **hybrid** | Применяется | 52,000 RUB/т + CPI-индексация |

## Ключевые функции

| Функция | Назначение |
|---------|-----------|
| `load_formulas(contract_id?, supplier_id?, active_only=True)` | Загрузка из БД |
| `calculate_price(formula, volume_tons, market_indices?)` | Расчёт итоговой цены |
| `_calc_indexation(formula, indices)` | Вычисление индексации |
| `sensitivity_analysis(formula, volume, indices, delta_pct=10, parameters?)` | Анализ влияния параметров |
| `backtest_formula(formula, volume, indices, months=12)` | Сравнение с рыночными ценами |
| `compare_formulas(contract_ids[], volume, indices?)` | Сравнение нескольких формул |
| `analyze_volume_discounts(formula)` | Прогрессивная шкала скидок |
| `_clone_formula(formula)` | Клонирование для вариаций |

## Sensitivity-анализ

Для каждого доступного параметра формулы:
1. Берётся текущее значение
2. Увеличивается на `delta_pct` (по умолчанию 10%)
3. Пересчитывается цена
4. Сравнивается с базовой → price_change, pct_change

Доступные параметры зависят от типа формулы: base_price, premium, volume_discount, logistics, FX_rate, CPI, commodity_price.

## Backtest

Для каждого месяца за N месяцев:
1. Берётся рыночная цена (market_prices, Россия)
2. Берётся экспортный паритет (market_prices, Китай)
3. Сравнивается с формульной ценой
4. Savings_if_fixed = market − formula (**только для fixed**)

ВАЖНО: Backtest использует `DATE('now', '-N months')`, поэтому тестовые данные должны быть актуальными.

## Тесты

`backend/tests/test_pricing_service.py` — 783 строки, 10 классов, ~45 тестов.

| Класс | Тестов | Что проверяет |
|-------|--------|--------------|
| TestLoadFormulas | 5 | Загрузка из БД, фильтры, неактивные |
| TestCalculatePrice | 12 | Базовая, премия, скидка, volume, logistics, penalty, комбинации |
| TestCalcIndexation | 7 | CPI, FX, commodity, без индексации, пустые индексы |
| TestCalculatePriceWithIndexation | 4 | Floating+FX, floating+CPI+premium, fixed игнорирует, hybrid |
| TestSensitivityAnalysis | 6 | Base, premium, FX, logistics, без компонентов, фильтр параметров |
| TestBacktestFormula | 5 | Ежемесячные результаты, diff, savings, нет savings для floating |
| TestCompareFormulas | 5 | Сортировка, компоненты, пропуск несуществующих, cheapest/most_expensive |
| TestAnalyzeVolumeDiscounts | 5 | Нет скидки, есть, tiers, 0% |
| TestCloneFormula | 3 | Клон сохраняет, независимость, None optional |
| TestEdgeCases | 9 | Нулевой/огромный объём, большая скидка, деление на ноль, округление |

### Fixtures (`conftest.py`)

- `in_memory_db` — in-memory SQLite с таблицами contract_pricing_formulas, market_prices
- `sample_formulas` — 4 формулы: fixed (50000 RUB), floating_fx (600 USD), floating_cpi (55000 RUB), hybrid (52000 RUB)

Связанные страницы: [[domains/pricing]] · [[code/backend-overview]] · [[code/routers]]
