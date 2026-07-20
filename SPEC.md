# Спецификация: Агентская система GenBI + LLM Wiki

## Problem Statement

Проект GenBI (аналитика закупок сырья алюминиевого производства) имеет 11 markdown-описаний агентов в `.claude/agents/`, NL→SQL движок в `ai_service.py`, и базу знаний в `knowledge/`. Однако система не является единым целым: агенты не связаны, нет оркестратора, нет памяти между сессиями, wiki не обновляется автоматически, код и знания живут раздельно. Разработчик тратит время на ручную координацию, повторное открытие контекста, и знания о проекте рассыпаны по markdown-файлам без кросс-ссылок.

## Solution

Построить новую агентскую систему с оркестратором для MiMoCode + LLM Wiki (по паттерну Karpathy) как память и база знаний проекта. Оркестратор маршрутизирует запросы к 16 специализированным агентам. LLM Wiki компилирует знания из raw sources один раз и поддерживает их актуальность через ingest/query/lint. Дизайн-прототипы генерируются через Pencil MCP.

## User Stories

1. As a developer, I want an orchestrator agent that routes my questions to the right domain agent, so that I don't have to remember which agent handles what
2. As a developer, I want a wiki-maintainer agent that automatically updates wiki pages when source files change, so that the knowledge base stays current without manual effort
3. As a developer, I want to ask a natural language question and get an answer backed by wiki context, so that I get synthesized knowledge instead of raw file searches
4. As a developer, I want the wiki to detect contradictions between pages, so that I don't act on outdated or conflicting information
5. As a developer, I want the wiki to flag orphan pages with no inbound links, so that I know which knowledge is disconnected
6. As a developer, I want architectural decision records (ADR) stored in wiki/adr/, so that I can understand why certain stack and design choices were made
7. As a developer, I want domain model pages in wiki/domains/ that explain pitch, coke, procurement, quality, logistics, pricing, budget, suppliers, and risks with cross-references, so that the domain knowledge is centralized
8. As a developer, I want code overview pages in wiki/code/ generated from AST analysis (via graphify), so that the architecture is documented from actual code
9. As a developer, I want bug/solution pages in wiki/bugs/ that document root causes and fixes, so that I don't re-investigate resolved issues
10. As a developer, I want feature specs in wiki/specs/ that document pricing formulas, NL→SQL engine, and other subsystems, so that the spec lives alongside the code
11. As a developer, I want a wiki index (wiki/index.md) that catalogs all pages with one-line summaries, so that I can quickly find what exists
12. As a developer, I want a wiki log (wiki/log.md) that records every ingest, query, and lint operation with timestamps, so that I can trace the wiki's evolution
13. As a developer, I want a wiki schema (wiki/SCHEMA.md) that defines page formats, naming conventions, and workflows, so that the LLM maintains consistent structure
14. As a developer, I want the backend-dev agent to reference wiki pages when implementing features, so that it follows established architecture
15. As a developer, I want the frontend-dev agent to reference wiki pages when building UI, so that it follows established design patterns
16. As a developer, I want a test-writer agent that generates tests based on wiki specs, so that tests cover documented behavior
17. As a developer, I want a code-reviewer agent that checks code against wiki ADRs and standards, so that reviews are grounded in agreed decisions
18. As a developer, I want a deploy-agent that handles build, environment setup, and deployment, so that I don't manually manage infrastructure
19. As a developer, I want the analitik-zakupok agent to answer questions about procurement volumes, prices, trends, and supplier comparisons using SQL, so that I get instant analytics
20. As a developer, I want the cenovik agent to explain contract pricing formulas (fixed/floating/hybrid), sensitivity analysis, and backtesting, so that I understand pricing structures
21. As a developer, I want the logist agent to track shipments, delays, ETA, and causes of deviations, so that I have logistics visibility
22. As a developer, I want the spec-po-kachestvu agent to analyze quality against TU/GOST standards and flag violations by supplier, so that quality issues are tracked
23. As a developer, I want the budgetnik agent to compare planned vs actual budget and calculate savings, so that I have financial oversight
24. As a developer, I want the planovschik agent to calculate raw material demand from production plans and check safety stock levels, so that I know if stock is sufficient
25. As a developer, I want the risk-analitik agent to compute HHI concentration, supplier dependency, and impact analysis, so that supply risks are quantified
26. As a developer, I want the data-inzhener agent to manage database schema, generate sample data, and validate data integrity, so that data quality is maintained
27. As a developer, I want the test-inzhener agent to write and run pytest tests for API endpoints, SQL validation, and edge cases, so that regressions are caught
28. As a developer, I want Pencil MCP integration to prototype UI designs programmatically, so that I can iterate on visual design without leaving the IDE
29. As a developer, I want the wiki to be a git-tracked directory of markdown files, so that I get version history and can diff knowledge changes
30. As a developer, I want the wiki to work with Obsidian graph view, so that I can visually explore knowledge connections
31. As a developer, I want the wiki ingest operation to touch 10-15 pages per source (updating cross-references, summaries, entity pages), so that knowledge is thoroughly integrated
32. As a developer, I want the wiki query operation to read index.md first, then drill into relevant pages, so that retrieval is fast without embedding infrastructure
33. As a developer, I want the wiki lint operation to run periodically (or on demand), so that drift, contradictions, and orphans are caught early
34. As a developer, I want agent prompts to include references to relevant wiki pages, so that agents have domain context beyond their immediate scope
35. As a developer, I want the orchestrator to handle multi-agent questions (e.g., "what's the total cost including logistics and quality penalties?"), so that complex queries get comprehensive answers

## Implementation Decisions

### Modules to build/modify

**New files (wiki layer):**
- `wiki/SCHEMA.md` — rules for page format, naming, ingest/query/lint workflows
- `wiki/index.md` — content catalog updated on every ingest
- `wiki/log.md` — append-only chronological record
- `wiki/adr/` — architectural decision records (ADR-001 through ADR-00N)
- `wiki/domains/` — domain model pages (pitch, coke, procurement, quality, logistics, pricing, budget, suppliers, risks)
- `wiki/code/` — code overview pages generated from AST (backend-overview, ai-service, pricing-engine, routers, frontend-overview, database)
- `wiki/bugs/` — bug/fix documentation
- `wiki/specs/` — feature specifications
- `wiki/sources/` — index pointers to raw sources

**New agent files:**
- `.claude/agents/orchestrator.md` — routes questions to domain agents, handles multi-agent queries
- `.claude/agents/wiki-maintainer.md` — manages wiki ingest/query/lint operations
- `.claude/agents/test-writer.md` — generates tests from wiki specs (distinct from test-inzhener which runs existing tests)
- `.claude/agents/code-reviewer.md` — reviews code against wiki ADRs and standards
- `.claude/agents/deploy-agent.md` — build, env setup, deployment

**Modified agent files (11 existing):**
- All 11 existing agents get updated frontmatter with `wiki_context` field pointing to relevant wiki pages
- All agents get a new section: "## Wiki Context" listing pages they should read for background knowledge
- Agent boundaries remain unchanged (each agent still only touches its designated tables/files)

### Architecture

- Orchestrator reads the user's question, determines which agent(s) handle it, dispatches via MiMoCode's Actor tool
- For multi-agent questions, orchestrator dispatches to multiple agents in parallel, then synthesizes
- Wiki-maintainer is a special agent: it can be invoked by orchestrator OR directly by the user for ingest/lint operations
- All agents read from wiki/ for context but never write to it (only wiki-maintainer writes)
- Wiki pages use YAML frontmatter (title, type, created, updated, sources, tags) for Dataview/Obsidian compatibility
- Cross-references use `[[wiki/page-name]]` wikilink syntax

### Schema

- Wiki page types: `domain`, `code`, `adr`, `bug`, `spec`
- Page naming: `kebab-case.md` (e.g., `pitch.md`, `ai-service.md`, `001-stack-choice.md`)
- Index format: category → page link → one-line summary → metadata
- Log format: `## [YYYY-MM-DD HH:MM] operation | target | details`

### Interfaces

- Orchestrator interface: receives natural language question, returns synthesized answer with source citations
- Wiki-maintainer ingest: receives file path or glob pattern, returns list of updated pages
- Wiki-maintainer lint: receives no args, returns list of issues found
- Wiki-maintainer query: receives question, returns answer with wiki page citations
- All domain agents: receive question, return answer with SQL + data + recommendation (unchanged format)

## Testing Decisions

- Test external behavior, not implementation details
- Orchestrator: test routing (given question X, dispatches to agent Y) — mock agent responses
- Wiki-maintainer ingest: test that ingesting a known source produces expected page updates
- Wiki-maintainer lint: test that known contradictions/orphans are detected
- Wiki-maintainer query: test that relevant pages are found and synthesized correctly
- Existing 62 pricing tests must continue to pass (no changes to pricing engine)
- API endpoint tests: each router tested with happy path + error case
- Integration test: end-to-end question → orchestrator → agent → answer with wiki context
- Prior art: `backend/tests/test_pricing_service.py` (62 tests), `backend/tests/conftest.py` (fixtures)

## Out of Scope

- Embedding-based vector search (index.md is sufficient for ~200 pages; upgrade path documented)
- GUI, user authentication, role-based access (system is for developer only)
- External team collaboration (single-developer wiki, git-backed)
- Real-time streaming of agent responses
- Migration from SQLite to PostgreSQL
- Multi-language support (Russian-only)
- Production deployment pipeline (deploy-agent handles local dev environment only)

## Further Notes

- The LLM Wiki pattern is based on Karpathy's gist (https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
- Pencil MCP is installed locally and in VS Code — integration is via MCP protocol
- Graphify is already installed in the project (`graphify-out/`) — used for AST-based code overview generation
- The wiki starts small (ingest existing knowledge/ and code) and compounds over time
- The wiki is the single source of truth for architectural decisions — ADRs replace ad-hoc comments in code
- Agent prompts should be kept concise; wiki provides the deep context that agents read on demand
