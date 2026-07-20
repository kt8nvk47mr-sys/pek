---
title: Раунд 2 — Frontend исправления
type: bug
created: 2026-07-20
updated: 2026-07-20
sources:
  - PLAN.md
tags: [баг, frontend, dark-mode, сортировка, пагинация]
---

# Раунд 2 — Frontend исправления (2026-07-20)

## Краткое описание

Массовое улучшение frontend: dark mode, сортировка таблиц, пагинация, accessibility.

## Dark mode (F1-F5)

| # | Компонент | Проблема | Решение |
|---|-----------|----------|---------|
| F1 | AutoChart | grid/tick захардкожены | `gridColor(dark)`, `tickColor(dark)` |
| F2 | SensitivityTornado | grid/tick захардкожены | `gridColor(dark)`, `tickColor(dark)` |
| F3 | CalculatorTab | grid/tick захардкожены | `gridColor(dark)`, `tickColor(dark)` |
| F4 | StatCard | нет dark: вариантов | `dark:bg-` модификаторы |
| F5 | WorldMap | SVG fill/stroke захардкожены | `dark:[fill:]` |

## Таблицы (F6)

**Проблема:** Все таблицы без сортировки.
**Решение:** Кликабельные заголовки столбцов с индикаторами направления (ArrowUpDown/ArrowUp/ArrowDown).
**Файлы:** `Inventory.tsx`, `Logistics.tsx`, `Budget.tsx`

## Dashboard (F7-F8, F12)

| # | Проблема | Решение |
|---|----------|---------|
| F7 | KPI не кликабельны | `Link` на соответствующий модуль |
| F8 | Нет выбора периода | Переключатель 3/6/12 мес |
| F12 | Нет skeleton loading | `.skeleton` класс |

## Chat (F9, F18)

| # | Проблема | Решение |
|---|----------|---------|
| F9 | Теряет историю | `localStorage` (макс. 100 сообщений) |
| F18 | Input без label | `aria-label="Введите вопрос"` |

## WorldMap (F10)

**Проблема:** Таблица без пагинации.
**Решение:** `Pagination` компонент, PAGE_SIZE=20.

## Accessibility (F11, F13-F18)

| # | Проблема | Решение |
|---|----------|---------|
| F11 | FormulaDetailDrawer без Escape | keydown handler + focus trap |
| F13 | grid-cols-4 без responsive | `sm:grid-cols-2 lg:grid-cols-4` |
| F14 | Alerts dropdown без max-width | `max-w-[calc(100vw-2rem)]` |
| F16 | NavLink без aria-current | `aria-current="page"` |
| F18 | Chat input без label | `aria-label` |

## Статистика

- **Frontend задач:** 12/12 выполнено
- **Файлов затронуто:** 8
