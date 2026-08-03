## Problem Statement

Приложение GenBI прошло 4 раунда исправлений (159 задач), но аудит выявил 19 нерешённых проблем: критические уязвимости безопасности (SQL-инъекция, открытые API без auth), нарушения надёжности frontend (conditional hook call, reconnect loop), рассинхронизация агентской системы (дублирование orchestrator, отсутствующие wiki-страницы), и накопившийся технический долг (дублирование кода, отсутствие тестов для 5 сервисов, dead code).

## Solution

Полный раунд коррекции из 19 задач в 4 категориях: безопасность (3 задачи), надёжность (5 задач), агентская система и wiki (6 задач), качество кода (6 задач). Приоритизация: безопасность → надёжность → агенты → качество.

## User Stories

1. As a developer, I want SQL injection in import_service fixed immediately, so that an attacker cannot execute arbitrary SQL through the CSV import endpoint
2. As a developer, I want an AUTH_REQUIRED feature flag, so that I can run the app without auth in dev but enforce it in production
3. As a developer, I want JWT_SECRET_KEY validation at startup when auth is enabled, so that I don't accidentally deploy with the default secret
4. As a developer, I want Dashboard hooks moved above conditional returns, so that the component doesn't violate React Rules of Hooks
5. As a developer, I want useWebSocket to not reconnect infinitely, so that the app doesn't spam WebSocket connections when onMessage is not memoized
6. As a developer, I want connection leaks fixed in import_service, chat_history, and report_service, so that database connections are always properly closed
7. As a developer, I want error states on Inventory, Logistics, Negotiations, and WorldMap pages, so that users see a meaningful error message instead of a blank table when the API fails
8. As a developer, I want DataTable generic type fixed, so that I don't need `as unknown as Record<string, unknown>[]` casts on 15 pages
9. As a developer, I want the orchestrator routing table synchronized between commands/ and agents/, so that all 22 agents are reachable through the orchestrator
10. As a developer, I want a wiki/domains/negotiations.md page, so that the negotiator agent has a valid wiki_context reference
11. As a developer, I want a wiki/domains/energy.md page, so that the energik agent has a domain model for energy tables
12. As a developer, I want the wiki log updated through 2026-07-24, so that it reflects actual wiki changes
13. As a developer, I want the encoding artifact in SCHEMA.md fixed, so that the page reads correctly in Russian
14. As a developer, I want typos in analitik-zakupok.md fixed, so that the agent documentation is professional
15. As a developer, I want a useSortable hook, so that sorting logic is not duplicated across 5+ pages
16. As a developer, I want MaterialSidebar either used or removed, so that there is no dead code in the codebase
17. As a developer, I want useTrainingSession to return errors through state instead of alert(), so that the UI handles errors gracefully
18. As a developer, I want useMemo on derived data in Budget, Negotiations, and WorldMap, so that sorting/filtering doesn't recalculate on every render
19. As a developer, I want tests for forecast_service, budget_service, report_service, import_service, and cache, so that 5 untested services have coverage
20. As a developer, I want validation.py and integrations.py either implemented or removed, so that there are no stub routers in the API

## Implementation Decisions

### Security (Category A)

**A1 — SQL injection in import_service:**
- Add a whitelist of allowed table names (from the existing TABLES list in data_service)
- Validate `table_name` against the whitelist before any SQL execution
- Return 400 if table_name is not in the whitelist
- Apply to both `PRAGMA table_info()` and `INSERT INTO` calls

**A2 — Auth feature flag:**
- New environment variable `AUTH_REQUIRED` (default: `false`)
- When `false`: all endpoints open (current behavior)
- When `true`: `Depends(require_auth)` applied to all data routers
- Implementation: conditional dependency injection in main.py router includes
- Update `.env.example` with `AUTH_REQUIRED=false`

**A3 — JWT_SECRET_KEY validation:**
- On startup, if `AUTH_REQUIRED=true` and `SECRET_KEY` equals the default value, log a warning
- Do not crash (dev convenience), but make the warning prominent

### Reliability (Category B)

**B1 — Dashboard conditional hook call:**
- Move `useTheme()` and `useRole()` calls above all conditional returns
- Store role/theme in variables, use them after early returns
- No component splitting needed — just reorder hooks

**B2 — useWebSocket reconnect loop:**
- Wrap `onMessage` in `useCallback` at every call site (Dashboard, Logistics, AlertsPanel)
- Add a reconnect limit (e.g., max 5 attempts) with exponential backoff
- Log reconnection attempts for debugging

**B3 — Connection leaks:**
- Replace `get_connection()` + manual `conn.close()` with `get_conn()` context manager in:
  - `import_service.py` (lines 159-181)
  - `chat_history.py` (all connection sites)
  - `report_service.py` — replace `sqlite3.connect(str(DB_PATH))` with `get_conn()`
- Ensure `finally` blocks close connections even on exceptions

**B4 — Error states on 4 pages:**
- Add `isError` state + `ErrorState` component to Inventory, Logistics, Negotiations, WorldMap
- Follow the pattern already used in Dashboard and Budget
- Show inline error message with retry button

**B5 — DataTable generic fix:**
- Relax the generic constraint in DataTable to accept `Record<string, unknown>[]`
- Remove `as unknown as` casts from all 15 call sites
- Ensure type safety is maintained for column accessors

### Agent System & Wiki (Category C)

**C1 — Orchestrator routing table:**
- Update `commands/orchestrator.md` to include 4 new agents: energik, technolog, strateg-zakupok, negotiator
- Synchronize with `agents/orchestrator.md` (which already has 19 routes)
- Final count: 22 agents in both files

**C2 — wiki/domains/negotiations.md:**
- Create domain model page covering: opponents, negotiations, audio_recordings, transcripts, transcript_segments, opponent_profiles, negotiation_strategies, simulation_sessions
- Include relationships, business rules, key queries
- Follow format of existing domain pages (e.g., procurement.md)

**C3 — wiki/domains/energy.md:**
- Create domain model page covering: energy_contracts, energy_consumption, gas_contracts, oil_products, coal
- Document the energik agent's domain scope
- Include relationships to procurement domain

**C4 — Wiki log update:**
- Add missing entries for 2026-07-23 and 2026-07-24
- Document: digital-twin.md creation, negotiator/energik/technolog/strateg-zakupok agent additions, wiki page updates

**C5 — SCHEMA.md encoding fix:**
- Replace "三位数字ами" with "трёхзначными цифрами" at line 76

**C6 — analitik-zakupok typos:**
- Fix "urchases" → "purchases"
- Fix "фактапоставок" → "факта поставок"
- Fix missing space after colon before list

### Code Quality (Category D)

**D1 — useSortable hook:**
- Create `frontend/src/hooks/useSortable.ts`
- Generic hook: `useSortable<T>(data: T[], defaultSortKey?: keyof T)` returns `{ sorted, handleSort, sortConfig }`
- Replace inline sorting in Inventory, Logistics, Budget, WorldMap, Negotiations

**D2 — MaterialSidebar:**
- Check if any planned feature references it
- If not: delete the file and its exports
- If yes: add a comment explaining planned usage

**D3 — useTrainingSession alert():**
- Replace `alert()` calls with state-based error handling
- Return error through hook state, let Training.tsx display inline error

**D4 — useMemo for derived data:**
- Add `useMemo` for `sorted` in Budget.tsx
- Add `useMemo` for `sorted` in Negotiations.tsx
- Add `useMemo` for `filtered` and `totalByMaterial` in WorldMap.tsx

**D5 — Tests for 5 services:**
- `test_forecast_service.py` — Holt's linear trend, edge cases (empty data, single point)
- `test_budget_service.py` — plan vs actual, quarterly aggregation, division by zero
- `test_report_service.py` — PDF generation for all 3 report types
- `test_import_service.py` — CSV parsing, auto-mapping, validation, SQL injection prevention
- `test_cache.py` — TTL expiry, max size, eviction

**D6 — Stub routers:**
- `validation.py`: implement actual data validation or return meaningful status (not just `{"status": "ok"}`)
- `integrations.py`: implement ERP/MES status check or remove from router list

## Testing Decisions

- Test external behavior, not implementation details
- All new tests use in-memory SQLite (pattern from `conftest.py`)
- Security tests: verify SQL injection is blocked with malicious table_name
- Auth tests: verify AUTH_REQUIRED flag toggles protection
- Frontend: verify error states render correctly when API returns error
- Prior art: `test_pricing_service.py` (62 tests), `test_data_service.py` (35 tests), `test_api_smoke.py` (25 tests)

## Out of Scope

- Migration from SQLite to PostgreSQL (documented in ADR-001)
- Production deployment pipeline (dev-only scope)
- Embedding-based vector search for wiki
- Multi-language support
- Real-time streaming optimizations beyond existing SSE
- Reducing few-shot examples in ai_service.py (user decision: keep all 52)

## Further Notes

- Порядок выполнения: A1→A2→A3 → B1→B2→B3 → C1→C2→C3→C4→C5→C6 → B4→B5 → D1→D2→D3→D4→D5→D6
- Все изменения должны пройти `npm run lint` (frontend) и `python -m pytest` (backend)
- TypeScript compilation must pass after every frontend change
- Wiki changes require wiki-maintainer agent protocol (read SCHEMA.md first)
