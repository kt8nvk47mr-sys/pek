---
title: "Спецификация: Pricing Engine"
type: spec
created: 2026-07-16
updated: 2026-07-16
sources:
  - backend/services/pricing_service.py
  - backend/tests/test_pricing_service.py
  - knowledge/BUSINESS_PROCESSES.md
tags: [pricing, формулы, расчёт, sensitivity, backtest, спецификация]
---

# Спецификация: Pricing Engine

## Назначение

Движок ценообразования вычисляет итоговую цену контракта по формуле с компонентами. Поддерживает три типа формул: fixed, floating, hybrid.

## Типы формул

| Тип | Описание | Индексация |
|-----|---------|-----------|
| **fixed** | Фиксированная цена | Не применяется |
| **floating** | Плавающая цена | CPI / FX / Commodity |
| **hybrid** | Гибридная (фиксированный base + индексация) | CPI / FX / Commodity |

## Формула расчёта

```
final_price = base_price + indexation + premium_discount − volume_discount + logistics
```

### Компоненты

| # | Компонент | Формула | Условие |
|---|-----------|---------|---------|
| 1 | **base_price** | Из формулы | Всегда |
| 2 | **indexation** | CPI / FX / Commodity | Только floating/hybrid |
| 3 | **premium_discount** | `base × premium_pct / 100` | Если задан |
| 4 | **volume_discount** | `(base + indexation + premium) × discount_pct / 100` | Если volume ≥ threshold |
| 5 | **logistics** | `logistics_cost_per_ton` | Если logistics_included = False |
| 6 | **penalty_per_day** | `base × penalty_per_day_pct / 100` | Не в final_price |

### Индексация

| Тип | Формула | Применяется к |
|-----|---------|--------------|
| CPI | `base × (cpi_current / cpi_base − 1)` | Все валюты |
| FX | `base × (usd_rub / usd_rub_base − 1)` | Только USD |
| Commodity/LME | `base × (commodity_current / commodity_base − 1)` | Все |

**ВАЖНО:** FX-индексация **не применяется** к RUB-формулам (защита в коде).

## Dataclasses

### PricingFormula

```python
@dataclass
class PricingFormula:
    formula_id: str
    contract_id: str
    supplier_id: str
    formula_type: Literal["fixed", "floating", "hybrid"]
    base_price: float
    indexation: dict | None          # {"type": "cpi", "cpi_base": 100, "cpi_current": 110}
    premium_discount: dict | None    # {"premium_pct": 5.0}
    volume_discount_threshold: float | None
    volume_discount_pct: float | None
    logistics_cost_per_ton: float | None
    logistics_included: bool
    penalty_per_day_pct: float | None
    currency: Literal["RUB", "USD"]
    valid_from: str | None
    valid_to: str | None
    notes: str | None
```

### PriceCalculation

```python
@dataclass
class PriceCalculation:
    formula_id: str
    contract_id: str
    supplier_id: str
    base_price_ton: float
    indexation_adjustment: float
    premium_discount_amount: float
    volume_discount_amount: float
    logistics_cost_ton: float
    penalty_per_day: float
    final_price_ton: float
    currency: str
    volume_tons: float
    total_cost: float
    components: list[FormulaComponent]
```

### SensitivityResult

```python
@dataclass
class SensitivityResult:
    parameter: str
    base_value: float
    delta_pct: float
    price_before: float
    price_after: float
    price_change: float
    price_change_pct: float
```

### BacktestResult

```python
@dataclass
class BacktestResult:
    period: str
    formula_price_avg: float
    market_price_avg: float
    export_parity_avg: float
    diff_rub: float
    diff_pct: float
    savings_if_fixed: float
    currency: str
```

## API-эндпоинты

| Эндпоинт | Метод | Описание |
|----------|-------|---------|
| `/api/pricing/formulas` | GET | Загрузка формул |
| `/api/pricing/calculate` | POST | Расчёт цены |
| `/api/pricing/sensitivity` | POST | Анализ чувствительности |
| `/api/pricing/backtest` | POST | Бэктест формулы |
| `/api/pricing/compare` | POST | Сравнение формул |

## Sensitivity-анализ

Для каждого параметра формулы:
1. Берётся текущее значение
2. Увеличивается на `delta_pct` (по умолчанию 10%)
3. Пересчитывается цена
4. Сравнивается с базовой → price_change, pct_change

Доступные параметры: base_price, premium, volume_discount, logistics, FX_rate, CPI, commodity_price.

## Backtest

Для каждого месяца за N месяцев:
1. Рыночная цена (market_prices, Россия)
2. Экспортный паритет (market_prices, Китай)
3. Сравнение с формульной ценой
4. Savings_if_fixed = market − formula (**только для fixed**)

**ВАЖНО:** Backtest использует `DATE('now', '-N months')`, поэтому тестовые данные должны быть актуальными.

## Тесты

`backend/tests/test_pricing_service.py` — 10 классов, 62 тестов.

| Класс | Тестов | Что проверяет |
|-------|--------|--------------|
| TestLoadFormulas | 5 | Загрузка из БД, фильтры, неактивные |
| TestCalculatePrice | 12 | Базовая, премия, скидка, volume, logistics, penalty |
| TestCalcIndexation | 7 | CPI, FX, commodity, без индексации |
| TestCalculatePriceWithIndexation | 4 | Floating+FX, floating+CPI, fixed, hybrid |
| TestSensitivityAnalysis | 7 | Base, premium, FX, logistics, фильтр параметров |
| TestBacktestFormula | 5 | Ежемесячные результаты, diff, savings |
| TestCompareFormulas | 5 | Сортировка, компоненты, cheapest/most_expensive |
| TestAnalyzeVolumeDiscounts | 6 | Нет скидки, есть, tiers, 0% |
| TestCloneFormula | 3 | Клон сохраняет, независимость |
| TestEdgeCases | 8 | Нулевой/огромный объём, деление на ноль |

### Fixtures

- `in_memory_db` — in-memory SQLite с таблицами contract_pricing_formulas, market_prices
- `sample_formulas` — 4 формулы: fixed, floating_fx, floating_cpi, hybrid

## Связанные страницы

- [[code/pricing-engine]] — реализация в коде
- [[domains/pricing]] — доменная модель ценообразования
- [[code/backend-overview]] — общая архитектура
