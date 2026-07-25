# 05 — Training Lifecycle + History + TTS

**What to build:** Full training lifecycle — start a session, continue with AI opponent, get evaluated, receive hints — plus history, stats, leaderboard, and text-to-speech synthesis. The router becomes a thin HTTP layer for all remaining endpoints.

**Blocked by:** 01 (OpenAI Client Adapter), 03 (Audio Recording + Transcription), 04 (NLP Profiles + Strategy).

**Status:** done

- [x] Training sessions can be started, continued, evaluated, and hinted
- [x] Training history, per-session stats, and leaderboard are queryable
- [x] Individual training sessions can be retrieved
- [x] Text-to-speech synthesis works with selectable voices
- [x] Training sessions persisted and loaded from the database
- [x] Router is now ~80 lines total — all remaining endpoints delegate to service
- [x] Full business scenario test: create opponent → analyze → start training → continue → evaluate → check history/stats
- [x] Existing tests still pass
