# 01 — OpenAI Client Adapter

**What to build:** All OpenAI calls in the codebase go through a single lazy-singleton client with configurable model, timeout, and retry. Developers swap in a mock for tests without touching call sites.

**Blocked by:** None — can start immediately.

**Status:** done

- [x] Any service can obtain a shared OpenAI client via a factory function without creating its own instance
- [x] Transient errors trigger automatic retries with configurable backoff
- [x] Timeouts are configurable and respected per-call
- [x] Tests verify retry logic and that the client can be replaced with a mock
- [x] Existing call sites migrated to the new client; existing tests still pass
