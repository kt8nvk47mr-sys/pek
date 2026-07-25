# 03 — Audio Recording + Transcription

**What to build:** Upload audio files, transcribe them via Whisper, and browse recordings, transcripts, and segments — all through the service layer.

**Blocked by:** None — can start immediately.

**Status:** done

- [x] Audio files can be uploaded and stored
- [x] Uploaded audio can be transcribed via Whisper integration
- [x] Recordings, transcripts, and segments can be listed
- [x] Whisper integration lives in the service, not inline in the router
- [x] Tests cover upload, transcription (mocked Whisper), failure handling, and listing with in-memory SQLite
- [x] Existing tests still pass
