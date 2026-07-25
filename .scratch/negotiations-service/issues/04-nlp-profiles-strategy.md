# 04 — NLP Profiles + Strategy + Recommendations

**What to build:** Analyze transcripts to build opponent profiles, generate negotiation strategies, and provide AI-powered recommendations — all using the OpenAI client from ticket 01 and opponent data from ticket 02.

**Blocked by:** 01 (OpenAI Client Adapter), 02 (Opponent + Negotiation CRUD).

**Status:** done

- [x] Transcripts can be analyzed to extract opponent behavioral profiles
- [x] Profiles are stored and retrievable per opponent
- [x] Strategy recommendations generated from opponent profile and negotiation context
- [x] AI recommendations produced from transcript analysis
- [x] Opponents can be compared against each other
- [x] Profile JSON parsing centralized in the service
- [x] Tests verify prompt construction and response parsing with mock OpenAI
- [x] Existing tests still pass
