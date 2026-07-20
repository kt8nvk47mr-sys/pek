# Graph Report - .  (2026-07-16)

## Corpus Check
- 92 files · ~51,026 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 349 nodes · 494 edges · 58 communities (19 shown, 39 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.8)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Pricing Engine
- Frontend Dependencies
- Price Data
- Materials & Smelting
- Forecast Module
- Data Service API
- Pricing Shared Logic
- Chat & AI Models
- TypeScript Config
- Budget & Alerts
- Indexation Formulas
- Core Data Models
- Analytics & Suppliers
- Inventory Module
- Formula Engine
- Supply Chain Domain
- Alerts API Client
- Inventory UI
- Backtest Results
- Type Definitions
- Theme & Layout
- Ponytail Skills
- Alerts Summary
- Formula Comparison
- TS Compiler Options
- App Entry & Routing
- Coke Analytics
- Logistics Module
- Chat Interface
- Export Patterns
- Alert Conditions
- Quality Module
- Formula Spec
- Research Findings
- Client Components
- Budget Facts
- Question Mapping
- Documentation
- Data Tables
- Backend Init
- Routers Init
- Services Init
- ThemeProvider
- PostCSS Config
- Tailwind Config
- Vite Config
- README
- Requirements
- Research Brief
- AI Research
- Community 53
- Community 54
- Community 55
- Community 56
- Community 57

## God Nodes (most connected - your core abstractions)
1. `_make_formula()` - 59 edges
2. `get_connection()` - 31 edges
3. `compilerOptions` - 16 edges
4. `TestCalculatePrice` - 14 edges
5. `df_to_records()` - 12 edges
6. `TestEdgeCases` - 9 edges
7. `get_all_alerts()` - 8 edges
8. `_make_forecast()` - 8 edges
9. `TestCalcIndexation` - 8 edges
10. `TestSensitivityAnalysis` - 8 edges

## Surprising Connections (you probably didn't know these)
- `_make_formula()` --calls--> `PricingFormula`  [EXTRACTED]
  backend/tests/test_pricing_service.py → frontend/src/types/index.ts
- `export_table()` --calls--> `get_connection()`  [INFERRED]
  backend/routers/export.py → backend/services/db.py
- `count_quality()` --calls--> `get_connection()`  [EXTRACTED]
  backend/services/data_service.py → backend/services/db.py
- `get_schema()` --calls--> `get_schema_description()`  [EXTRACTED]
  backend/main.py → backend/services/data_service.py
- `list_alerts()` --calls--> `get_all_alerts()`  [EXTRACTED]
  backend/routers/alerts.py → backend/services/alerts_service.py

## Import Cycles
- None detected.

## Communities (58 total, 39 thin omitted)

### Community 0 - "Pricing Engine"
Cohesion: 0.09
Nodes (37): coke_summary(), list_coke(), Petroleum Coke router., list_inventory(), Inventory router: остатки на складах., list_logistics(), Logistics router: трекинг поставок., list_purchases() (+29 more)

### Community 1 - "Frontend Dependencies"
Cohesion: 0.11
Nodes (25): alerts_summary(), list_alerts(), Alerts router: уведомления и проверка условий., Краткая сводка по алертам., budget_comparison(), Budget router: сравнение бюджета и факта., Сравнение плановых и фактических затрат., Alert (+17 more)

### Community 2 - "Price Data"
Cohesion: 0.08
Nodes (14): Core price calculation logic., Fixed formula with no premium, no volume discount, no logistics., Premium adds to base price., Negative premium is a discount., Volume discount applies when threshold is met., Volume discount does NOT apply below threshold., Exactly at threshold = discount applies., Logistics cost adds to price when not included. (+6 more)

### Community 3 - "Materials & Smelting"
Cohesion: 0.14
Nodes (23): get_coke_forecast(), get_market_forecast(), get_pitch_forecast(), Forecast router: прогноз цен на сырьё., Прогноз цены на пек на N месяцев., Прогноз цены на нефтяной кокс на N месяцев., Прогноз рыночной цены на пек на N месяцев., forecast_coke() (+15 more)

### Community 4 - "Forecast Module"
Cohesion: 0.09
Nodes (22): compilerOptions, allowImportingTsExtensions, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+14 more)

### Community 5 - "Data Service API"
Cohesion: 0.10
Nodes (19): axios, dependencies, axios, react, react-dom, react-router-dom, recharts, name (+11 more)

### Community 6 - "Pricing Shared Logic"
Cohesion: 0.14
Nodes (15): get_kpi(), get_schema(), FastAPI приложение для GenBI: Снабжение алюминиевого производства., ChatRequest, ChatResponse, Pydantic модели для API., chat(), Chat router: NL→SQL AI-ассистент. (+7 more)

### Community 7 - "Chat & AI Models"
Cohesion: 0.17
Nodes (6): _make_formula(), Build a PricingFormula with sensible defaults, override any field., FX indexation should NOT apply to RUB-denominated formulas., TestAnalyzeVolumeDiscounts, TestCalcIndexation, PricingFormula

### Community 8 - "TypeScript Config"
Cohesion: 0.12
Nodes (17): autoprefixer, devDependencies, autoprefixer, postcss, tailwindcss, @types/react, @types/react-dom, typescript (+9 more)

### Community 9 - "Budget & Alerts"
Cohesion: 0.21
Nodes (7): _insert_market_price(), Tests for backend.services.pricing_service., Backtest uses DATE('now', '-N months') so test data must be recent., Savings_if_fixed only applies to fixed formulas., Floating formulas have zero savings_if_fixed., No market prices → empty results., TestBacktestFormula

### Community 10 - "Indexation Formulas"
Cohesion: 0.18
Nodes (3): Large negative discount — price should still be positive., Final price should be rounded to 2 decimals., TestEdgeCases

### Community 11 - "Core Data Models"
Cohesion: 0.20
Nodes (3): Formula with only base_price should have only base_price in sensitivity., Results should reflect all available parameters., TestSensitivityAnalysis

### Community 12 - "Analytics & Suppliers"
Cohesion: 0.33
Nodes (9): check_referential_integrity(), find_file(), load_dataset(), main(), DataFrame, Валидация и загрузка данных для Generative BI MVP — Закупки КУП Запуск: python v, Найти файл датасета (CSV, XLSX, JSON) в data/ или data/sample/., validate() (+1 more)

### Community 13 - "Inventory Module"
Cohesion: 0.22
Nodes (8): compilerOptions, allowSyntheticDefaultImports, composite, module, moduleResolution, skipLibCheck, include, vite.config.ts

### Community 14 - "Formula Engine"
Cohesion: 0.36
Nodes (3): _insert_formula(), Insert a formula dict into the DB cursor., TestLoadFormulas

### Community 16 - "Alerts API Client"
Cohesion: 0.33
Nodes (5): in_memory_db(), Shared fixtures for pricing_service tests., In-memory SQLite DB with contract_pricing_formulas and market_prices tables., Three representative formula types: fixed, floating, hybrid., sample_formulas()

## Knowledge Gaps
- **82 isolated node(s):** `name`, `private`, `version`, `type`, `dev` (+77 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **39 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `_make_formula()` connect `Chat & AI Models` to `Price Data`, `Budget & Alerts`, `Indexation Formulas`, `Core Data Models`, `Supply Chain Domain`, `Inventory UI`, `Backtest Results`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Why does `get_connection()` connect `Frontend Dependencies` to `Pricing Engine`, `Materials & Smelting`, `Pricing Shared Logic`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Why does `_monthly_avg()` connect `Materials & Smelting` to `Frontend Dependencies`?**
  _High betweenness centrality (0.007) - this node is a cross-community bridge._
- **What connects `name`, `private`, `version` to the rest of the system?**
  _82 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Pricing Engine` be split into smaller, more focused modules?**
  _Cohesion score 0.08985200845665962 - nodes in this community are weakly interconnected._
- **Should `Frontend Dependencies` be split into smaller, more focused modules?**
  _Cohesion score 0.1103448275862069 - nodes in this community are weakly interconnected._
- **Should `Price Data` be split into smaller, more focused modules?**
  _Cohesion score 0.07692307692307693 - nodes in this community are weakly interconnected._