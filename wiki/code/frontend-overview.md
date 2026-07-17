---
title: Frontend — структура интерфейса
type: code
created: 2026-07-16
updated: 2026-07-16
sources:
  - frontend/src/
  - frontend/package.json
  - frontend/vite.config.ts
  - frontend/tailwind.config.js
tags: [frontend, react, typescript, vite, tailwind, spa]
---

# Frontend — структура интерфейса

## Обзор

GenBI — SPA для аналитики снабжения алюминия. React 18 + TypeScript + Vite + Tailwind CSS.

## Стек

| Компонент | Технология |
|-----------|-----------|
| UI framework | React 18 |
| Language | TypeScript (strict, ES2020) |
| Bundler | Vite 5 |
| Styling | Tailwind CSS (dark mode: class) |
| Charts | Recharts |
| HTTP client | Axios |
| Routing | React Router v6 |
| Dev proxy | `/api` → `localhost:8000` |

## Структура файлов

```
frontend/src/
├── main.tsx              # ReactDOM root + ThemeProvider
├── App.tsx               # BrowserRouter + Routes + PageTransition
├── index.css             # Tailwind + keyframe-анимации
├── api/
│   └── client.ts         # Axios instance + все API-функции
├── components/
│   ├── Layout.tsx        # Sidebar + Outlet + mobile responsive
│   ├── Dashboard.tsx     # KPI cards + графики + прогноз
│   ├── Chat.tsx          # AI chat + auto-charting + SQL display
│   ├── Inventory.tsx     # Paginated table + filters + export
│   ├── Logistics.tsx     # Supply tracking + status cards
│   ├── Pricing.tsx       # 4 tabs: Formulas, Calculator, Backtest, Compare
│   ├── Budget.tsx        # Plan vs Fact charts + details
│   ├── WorldMap.tsx      # SVG world map + trade flow arcs
│   ├── Digest.tsx        # News digest + market data
│   ├── KPICard.tsx       # Reusable KPI card
│   ├── AlertsPanel.tsx   # Bell notification dropdown
│   ├── Pagination.tsx    # Paginator with ellipsis
│   ├── SearchInput.tsx   # Debounced search
│   ├── ExportButton.tsx  # CSV/XLSX export dropdown
│   └── pricing/
│       └── shared.tsx    # Common pricing UI elements
├── context/
│   └── ThemeContext.tsx   # Light/dark toggle + localStorage
├── types/
│   └── index.ts          # 30+ TypeScript interfaces
└── utils/
    ├── export.ts         # exportTable() — download via <a>
    └── theme.ts          # Recharts dark mode helpers
```

## Маршрутизация

| Путь | Компонент | Описание |
|------|-----------|----------|
| `/` | Dashboard | KPI, графики, прогноз |
| `/chat` | Chat | AI-чат (вопрос → SQL → график) |
| `/inventory` | Inventory | Остатки на складах |
| `/logistics` | Logistics | Трекинг поставок |
| `/pricing` | Pricing | Ценообразование (4 подвкладки) |
| `/budget` | Budget | Бюджет vs факт |
| `/digest` | Digest | Дайджест + рынок |
| `/world` | WorldMap | Мировые торговые потоки |

## Иерархия компонентов

```
ThemeProvider (ThemeContext)
└── App
    └── BrowserRouter
        └── Layout (sidebar + alerts + theme toggle)
            └── PageTransition (CSS fade-in)
                └── [Dashboard | Chat | Inventory | ...]
```

## API-клиент (`api/client.ts`)

Axios instance, baseURL: `/api`, timeout: 30s. Все функции: `.then(r => r.data)`.

Ключевые функции: `getKPI()`, `sendChat()`, `getInventory()`, `getLogistics()`, `getPricingFormulas()`, `getFormulaDetail()`, `calculatePrice()`, `runSensitivity()`, `runBacktest()`, `compareContracts()`, `getVolumeDiscount()`, `getBudget()`, `getForecast()`, `getAlerts()`, `getAlertsSummary()`, `getSupplierComparison()`, `getPriceTrend()`, `getMarketComparison()`, `getDigestNews()`, `getDigestMarket()`, `generateDigest()`.

## Ключевые особенности

- **AutoChart** в Chat — определяет временной ключ, типы полей, автоматически выбирает LineChart/BarChart
- **Pricing** — самая сложная страница (946 строк), 4 подвкладки с sensitivity, backtest, compare
- **SVG-карта** — кастомная без внешних зависимостей для торговых потоков
- **Тема** — ThemeContext + localStorage + Tailwind dark class
- **Нет кастомных хуков** — все запросы через useEffect + useState
- **Анимации** — fadeInUp, shimmer (skeleton), pulse-soft, slideInRight, scaleIn, bounce-subtle

## Типы (`types/index.ts`)

25 интерфейсов в `types/index.ts` + 5 в `api/client.ts`: KPIMetrics, ForecastResult, InventoryItem, LogisticsItem, ChatResponse, PricingFormula, FormulaDetail, PriceCalcResult, SensitivityResult, CompareResult, BacktestResult, VolumeDiscountResult, BudgetResult, Alert, AlertsSummary, DigestNewsItem, DigestMarket и др.

## Build

- Vite: порт 3000, proxy `/api` → `localhost:8000`
- Tailwind: dark mode `class`, custom primary palette (50-900)
- TypeScript: strict, noUnusedLocals, noUnusedParameters

Связанные страницы: [[code/backend-overview]] · [[code/routers]] · [[domains/procurement]]
