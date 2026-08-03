---
title: "spec: Frontend Architecture Deepening — Domain Split Hooks + API + Chat + Dashboard"
status: ready-for-agent
created: 2026-07-26
labels: [enhancement, frontend, refactor]
estimated_effort: "5-6 hours (5 stages)"
---

## Problem Statement

The GenBI frontend has grown to 20+ pages and 60+ components, but the foundational modules (API client, hooks, page components) remain flat and shallow. Key problems:

1. **api/client.ts** — 30+ exported wrapper functions in a single file. The interface (30+ names) is nearly as complex as the implementation (2 generic functions + wrappers). No error handling abstraction, no retry logic, no domain grouping.

2. **hooks/index.ts** — 20+ React Query hooks in one 214-line file. Each is a thin useQuery wrapper. Understanding Pricing requires reading 4 hooks in hooks/index.ts + 4 functions in api/client.ts + 4 types in api/types.ts — knowledge is smeared across 3 files.

3. **Chat.tsx** — 359 lines combining 4 responsibilities: welcome screen UI, message UI, localStorage persistence, and API calls. The module is shallow (interface ≈ implementation).

4. **Dashboard.tsx + role dashboards** — role-switching via 4 if-blocks. Each role dashboard duplicates KPI card patterns (inline JSX instead of KPICard component), error handling, and layout structure.

5. **Negotiations.tsx** — the only page bypassing the api/hooks layer, calling fetch directly (lines 28, 52). No React Query caching, uses URLSearchParams instead of JSON body for creation.

6. **DataTable column definitions** — 8 pages repeat identical 6-line render patterns for simple text columns (boilerplate).

7. **features/pricing/** — the best-structured module, but CalculatorTab (227 lines) is itself a monolith mixing form, results, sensitivity, and volume discount.

## Solution

Refactor the frontend into domain-oriented deep modules through a 5-stage incremental process. Each stage is independently shippable and testable. No breaking changes to the user-facing application.

## User Stories

### Stage 1: Domain Split — Hooks
1. As a developer, I want pricing-related hooks (usePricingFormulas, useFormulaDetail, useCalculatePrice, useSensitivity, useBacktest, useCompareContracts, useVolumeDiscount) in a dedicated hooks/usePricing.ts module, so that I can find all pricing data-fetching logic in one place.
2. As a developer, I want inventory-related hooks (useInventory, useLogistics, useLogisticsCounts) in hooks/useInventory.ts, so that inventory data-fetching is co-located.
3. As a developer, I want dashboard-related hooks (useKpi, usePriceTrend, useMarketComparison, useZakupshchikDashboard, useAnalitikDashboard, useRukovoditelDashboard, useDirectorDashboard) in hooks/useDashboard.ts, so that dashboard data is grouped.
4. As a developer, I want digest-related hooks (useDigestNews, useDigestMarket, useDigestKeywords, useGlobalFlows) in hooks/useDigest.ts.
5. As a developer, I want chat hooks (useChatMutation) in hooks/useChat.ts.
6. As a developer, I want hooks/index.ts to re-export everything from the domain modules, so that existing imports continue to work without changes.
7. As a developer, I want each domain hook module to import only its own types from api/types.ts, so that type dependencies are minimal.
8. As a developer, I want to verify that all existing pages compile and render correctly after the hook split, so that no regressions are introduced.

### Stage 2: Domain Split — API Client
9. As a developer, I want pricing API functions (getPricingFormulas, getFormulaDetail, calculatePrice, runSensitivity, runBacktest, compareContracts, getVolumeDiscount) in api/pricing.ts.
10. As a developer, I want inventory/logistics API functions (getInventory, getLogistics, getLogisticsCounts) in api/inventory.ts.
11. As a developer, I want dashboard API functions (getKPI, getPriceTrend, getMarketComparison, getZakupshchikDashboard, getAnalitikDashboard, getRukovoditelDashboard, getDirectorDashboard) in api/dashboard.ts.
12. As a developer, I want digest API functions (getDigestNews, getDigestMarket, getDigestKeywords, getGlobalFlows) in api/digest.ts.
13. As a developer, I want chat/alerts/budget API functions in api/misc.ts.
14. As a developer, I want api/client.ts to keep only the core get/post functions and re-export from domain modules, so that the public API is preserved.
15. As a developer, I want each API domain module to import only get/post from client.ts and its own types, so that dependencies flow one way.

### Stage 3: Chat Decomposition
16. As a developer, I want a useChatState hook extracted from Chat.tsx, encapsulating message state, send logic, localStorage persistence, and clear functionality.
17. As a developer, I want a WelcomeScreen component extracted from Chat.tsx, rendering the empty-state chat UI with suggested questions.
18. As a developer, I want a MessageBubble component extracted from Chat.tsx, rendering a single message with avatar, content, SQL details, data table, and navigation links.
19. As a developer, I want a ThinkingIndicator component (the animated dots) extracted as a standalone component.
20. As a developer, I want Chat.tsx to become a thin orchestrator (~60 lines) composing useChatState + WelcomeScreen + MessageBubble + ThinkingIndicator.
21. As a user, I want the chat to behave identically after the refactoring — same welcome screen, same message flow, same persistence.

### Stage 4: Dashboard Normalization
22. As a developer, I want a role-to-dashboard mapping config (DASHBOARD_ROLES) replacing the 4 if-blocks in Dashboard.tsx.
23. As a developer, I want all 4 role dashboards to use the existing KPICard component instead of inline KPI card JSX, so that KPI styling is consistent and maintainable.
24. As a developer, I want DashboardZakupshchik, DashboardAnalitik, DashboardRukovoditel, and DashboardDirector to follow a consistent pattern: fetch data, render KPI row, render sections.
25. As a user, I want all dashboards to look and behave identically after the refactoring.

### Stage 5: Negotiations Normalization + DataTable Helpers
26. As a developer, I want Negotiations API functions (getOpponents, createOpponent) added to api/client.ts (or a new api/negotiations.ts), replacing direct fetch calls.
27. As a developer, I want a useOpponents hook using React Query for caching, replacing the inline useQuery in Negotiations.tsx.
28. As a developer, I want Negotiations form to use JSON body instead of URLSearchParams for the POST request.
29. As a developer, I want DataTable cell helper functions (textCell, numberCell, badgeCell) in components/ui/DataTable.tsx, so that column definitions are shorter and more consistent.
30. As a developer, I want at least 3 pages (Inventory, Negotiations, DashboardZakupshchik) updated to use the new cell helpers, as proof of concept.

## Implementation Decisions

### Module structure after refactoring

```
frontend/src/
  api/
    client.ts          — get/post + re-exports
    types.ts           — unchanged
    pricing.ts         — NEW: pricing API functions
    inventory.ts       — NEW: inventory/logistics API functions
    dashboard.ts       — NEW: dashboard API functions
    digest.ts          — NEW: digest API functions
    misc.ts            — NEW: chat, alerts, budget, health
  hooks/
    index.ts           — re-exports only
    usePricing.ts      — NEW
    useInventory.ts    — NEW
    useDashboard.ts    — NEW
    useDigest.ts       — NEW
    useChat.ts         — NEW
  pages/
    Chat.tsx           — reduced to ~60 lines
    Dashboard.tsx      — role config + thin orchestrator
    Negotiations.tsx   — uses api/hooks layer
    ...
  components/
    chat/              — NEW directory
      WelcomeScreen.tsx
      MessageBubble.tsx
      ThinkingIndicator.tsx
  features/
    pricing/           — unchanged (already well-structured)
```

### Key interfaces

- `useChatState()` returns `{ messages, input, setInput, handleSend, clearChat, loading }`
- `DASHBOARD_ROLES` is a `Record<Role, React.LazyExoticComponent>`
- `textCell(key)`, `numberCell(key, opts?)`, `badgeCell(key, mapping)` return `Partial<Column<T>>`

### Dependency direction

All imports flow: `pages → hooks → api → types`. No circular dependencies. Each domain module imports only its own types and shared utilities.

### Backward compatibility

- `hooks/index.ts` re-exports everything — zero import changes in pages
- `api/client.ts` re-exports everything — zero import changes in hooks
- All component props and behavior remain identical

## Testing Decisions

### What makes a good test

Tests should verify external behavior (rendered output, user interactions, API call patterns), not internal implementation details (state variables, function calls).

### Modules to test

1. **hooks/usePricing.ts** — test that each hook calls the correct API function with correct parameters, returns React Query state correctly. Prior art: existing `__tests__/DashboardRoles.test.tsx` and `__tests__/MaterialSidebar.test.tsx`.
2. **hooks/useChatState** — test message send, clear, persistence (localStorage mock). New test file.
3. **Chat decomposition** — smoke test that Chat renders welcome screen when empty, renders messages when populated. Prior art: existing smoke tests.
4. **Dashboard role config** — test that correct dashboard renders for each role. Prior art: existing `DashboardRoles.test.tsx`.
5. **Negotiations** — test that API calls go through the client layer. New test file.
6. **DataTable cell helpers** — unit test for textCell, numberCell, badgeCell output.

### Test approach

- Use existing in-memory SQLite pattern for backend-dependent tests (from `backend/tests/conftest.py`)
- Frontend tests use React Testing Library (already in project)
- No new testing frameworks or libraries needed

## Out of Scope

- Pricing feature decomposition (CalculatorTab split) — flagged as speculative, lower priority
- ThemeContext changes — no issues identified
- MaterialSidebar refactoring — works well as-is
- New features or UI changes — this is a pure refactoring spec
- Backend API changes — frontend-only
- State management migration — React Query is sufficient
- TypeScript strict mode migration — separate concern

## Further Notes

- This spec was generated from an architecture review that identified 7 candidates for deepening. The top 3 (hooks split, Chat decomposition, Negotiations normalization) plus API client split and Dashboard normalization were selected as the highest-value, lowest-risk improvements.
- The incremental 5-stage approach means each stage can be reviewed and merged independently. No big-bang refactoring.
- Estimated effort: Stage 1-2 (1-2 hours each), Stage 3 (1 hour), Stage 4 (1 hour), Stage 5 (30 min). Total: ~5-6 hours.
- The Pricing feature directory (`features/pricing/`) is already well-structured and serves as the model for how other modules should be organized.
