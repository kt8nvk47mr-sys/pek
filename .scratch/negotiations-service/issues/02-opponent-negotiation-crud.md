# 02 — Opponent + Negotiation CRUD

**What to build:** Create, read, update, and delete opponents and negotiations through a service layer. The HTTP router is a thin adapter that delegates all business logic and database access to the service.

**Blocked by:** None — can start immediately.

**Status:** done

- [x] Opponents can be listed, retrieved, created, updated, and deleted via the service
- [x] Negotiations can be listed and created via the service
- [x] All database access goes through a shared connection context manager — no raw connects in the router
- [x] Meaningful errors returned for not-found and validation failures (404/422 via HTTPException)
- [x] Router endpoints are thin delegates (~80 lines for these endpoints)
- [x] CRUD tests pass with in-memory SQLite; existing tests still pass
