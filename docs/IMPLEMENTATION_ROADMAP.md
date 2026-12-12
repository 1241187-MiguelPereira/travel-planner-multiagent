# Implementation roadmap and team work packages

**Status:** accepted Draft 2 planning baseline for offline foundation. Named team assignments remain pending. Only explicitly scoped implementation tasks are authorized; see APPROVAL.md. **Date:** 2026-12-12. Delivery 2027-01-14. Team of four; capacity and named assignments remain unconfirmed. Dates are target exit gates, not guarantees. Reference: MVP_SCOPE.md §12, G01–G08 and T01–T15; ARCHITECTURE.md and CONTRACTS.md.

## 1. Milestones and exit conditions

| Dates | Milestone | Objective exit condition |
|---|---|---|
| Dec 12–13 | Decision review and independent lab reproduction (parallel) | Gemini critique received and triaged; human scope/ADR decisions; share existing SPIKE-05 handoff privately; confirm colleague capacity/course questions. Historical evidence preserved. |
| Dec 14–16 | Product foundation | Separate approved local repository; target minimal domain contract/fixture agreement Dec 14 (not guaranteed). Lead builds shared runtime and four-role fixture shell; colleagues begin FL01/AC01 offline normalizers and SI01 city/airport/catalog slice as soon as agreed types available. F03/F04 parallel via ports; delegate workspace shell if peer capacity permits. Lock, CI, schema checks and fixture flow by Dec 16 target. |
| Dec 17–23 | Parallel domain delivery | Three specialists and real source adapters implemented against contracts, deterministic tests pass; common workspace and panels, coordinator, resource limiter and catalog integration. Live enablement only after rights/quota approval. |
| Dec 24–27 | Core integration | Target (not deferred by default): G02 full four-agent live run for a covered trip, actual MCP and actual source retrieval in all domains, no fabricated facts; G03 dependency/revision evidence, deterministic budget, integrated browser, partial failure behavior. Freeze shared interfaces by Dec 27. |
| Dec 28–Jan 3 | Independent work window | Optional independent pre-scoped tasks, UI accessibility/tests/docs/map/export if interfaces stable. Designate peer reviewer; no critical work depends on lead or holiday capacity. No breaking schema, live calls or quota changes. |
| Jan 4–8 | Core completion and feature freeze | If Dec 27 live target slips, reserve Jan 4–6 for CO04 recovery; all outstanding Must items first; add only basic map and rights-permitted export if capacity allows. Feature/scope freeze Jan 8. |
| Jan 9–11 | Release stabilization | G01–G08 checklist; no-key CI green; independent clean product install/demo, source/licence/secret review; representative approved live evals, sanitized traces, failure cases and browser smoke. |
| Jan 12–13 | Delivery prep | English presentation and rehearsal; genuine live evidence + labelled offline contingency; README, report if required, screenshots/video if time, release tag. Each member explains contribution. |
| Jan 14 | Delivery | Submit required artifacts and present. No fabricated gate or metric. |

Critical path: review/approval -> shared contracts + policy -> parallel domain slices -> full integration -> real gate -> stabilization -> delivery. REP-03 can run in parallel now and does not block design drafting; independent **product** reproduction remains mandatory at release. If contracts slip past Dec 16, reduce the initial fixture slice but keep shared types stable. If core slips past Dec 27, defer Could/non-essential Should. If G01–G08 not green by Jan 8, stop optional feature work. Escalate any missed Must/academic gate rather than silently downgrade.

## 2. Ownership and dependency boundaries

| Owner (provisional) | Primary scope | Cross-review |
|---|---|---|
| Tech Lead | Common contracts, resource policy, coordinator/runtime, API/session/SSE, foundation/CI, integration, minimum form/chat | Contract and live policy approval; architecture decisions |
| Member 2 | Flight vertical slice: provider/normalizer, agent + MCP handler, fixtures/tests, flight panel | Review accommodation domain PRs |
| Member 3 | Accommodation vertical slice: provider/catalog fallback, agent + MCP handler, fixtures/tests, stay panel | Review sightseeing domain PRs |
| Member 4 | Sightseeing vertical slice: catalog/enrichment, agent + MCP handler, itinerary tests/panel; map if time | Review flight domain PRs |

Names and availability must be confirmed. Lead retains schema/policy/coordinator authority, not every ordinary PR review. Member 4 owns catalog seed/lookup, Members 2–3 start offline adapters once minimal domain contracts agreed; assign a frontend-capable peer to workspace shell with agreed file ownership if available. Name a backup reviewer before Dec 27; no live or breaking changes during the independent work window. Confirm each member's platform, capacity, Python/TypeScript/Git comfort and preference; do not assume everyone can use Codex or a paid AI plan. One teammate also owns REP-03 reproduction and can work on their own machine without credentials. Each owner is accountable for end-to-end domain behavior and understanding, not just generating code. Shared source registry, quota policy and contract edits require lead review; one live operator at a time until safe coordinated accounting exists.

## 3. Foundation backlog (shared critical path, lead accountable)

These are issue-ready work packages. Start F01 and the minimum F02 domain slice locally. Issue-specific implementation scope and contract review still apply; the initial remote backlog was authorized and created after design approval. Paths correspond to the proposed repository layout, not existing files.

| ID / scope | Dependencies | Acceptance / tests |
|---|---|---|
| F01 — Repository, native launch and CI. `backend/pyproject.toml`, locks, `frontend/`, root docs/CI/config. | Approved ADRs/local offline work; collaboration/publication policy required before remote sharing | One uv lock and npm lock; pinned compatible runtimes; fixture startup; offline CI from clean checkout; generated artifacts/secret exclusions; local port only. No provider keys or paid runners. |
| F02 — Canonical domain/API/event schemas. `backend/.../domain`, `frontend/src/api`, contract tests. | F01 minimal project skeleton, reviewed CONTRACTS | Strict types and representative fixtures for all three domains; unknown vs zero, currency, dates, source evidence, statuses; OpenAPI TS and SSE schema/type drift checks. T03, T07, T08, T15–17, T20–21. Agree domain subset early, freeze wire schemas after tests/review. Domain owners sign off. |
| F03 — Shared runtime and provider policy. `runtime`, `providers/inference`, `mcp` boundary. | F02 | Atomic attempt/token/tool reservations, approved allowlists, no hidden retries, typed model adapter/fake, actual stdio fixture lifecycle, sanitized logs, injected-clock pacing/admission/deadline simulation, uncertain send handling. T09–T11, T13, T18. Five-call normal and replan critical-path simulation, stage-specific bounds, one live run and durable accounting authority. Resolve 90 s baseline before live full run. |
| F04 — Run store, REST/SSE and workspace shell. `api`, `storage` run store, `frontend/src/workspace`. | F02, F03 service port | Validated form, component selection, one run ID and sequence, session ownership, idempotency, terminal atomicity, replay, failure/partial UI, no secrets. T02, T03, T14–T15, T19–T20; browser fixture core. Peer may own workspace shell and browser tests with agreed props. |
| F05 — Minimal four-agent fixture foundation. `application`, `agents/coordinator`, shared test fixtures. | F02–F04 | Actual runner with fake model and real local MCP; coordinator assignment/composition, all three domains via fixture handlers, no prebuilt final response; one late-arrival replan and preserved IDs; T01/T02/T04/T09/T11/T16; five model attempts on normal three-domain fixture flow, real MCP and meaningful decisions. Domain placeholders explicitly synthetic, no claim of product real-source readiness. |

Do not build an elaborate abstraction or full UI before shared foundation. F03 may be done in parallel with F04 once ports are stable. If needed, freeze minimal F02 signatures before complete F05 so domain owners can start deterministic normalizer tests. Integrate small PRs daily rather than one end-of-week merge. No unrelated refactor across domains.

## 4. Domain work packages (early offline adapters after domain schema agreement; integration after F03 ports stable)

### FL — Flight Agent (Member 2)

**Paths:** `agents/flights`, `providers/flights`, own tool handler, `tests/flights`, `frontend/src/features/flights`. Shared registry changes reviewed. **Dependencies:** F02 contract, F03 bounded provider/MCP port, resolved route/airport catalog. SerpApi policy approval required before live use, not fixture normalizers.

| Issue | Definition of done |
|---|---|
| FL01 — Grounded flight adapter | Typed query; bounded outbound + return selection; validate matching legs, date/time offsets and currency; retain original source fields, no booking token exposure; use complete return-row price once only when semantics support it. Tests for wrong route/date, outbound-only, unknown price, two alternative return rows, party basis, malformed response/timeout. |
| FL02 — Agent and MCP handler | Deterministic discovery from approved task and immutable context, real stdio invocation, LLM selects authorized IDs, no unknown-as-zero or fabricated schedule. Partial/unavailable outcome; independent discovery and flight windows exposed to coordinator. Fixture contract tests. |
| FL03 — Flight results panel and evidence | Route/legs, selected option, price basis, availability/uncertainty, permitted links, alternative list if present. No real-time booking claim. Approved bounded live domain retrieval after human verification; sanitized evidence for G02. |

### AC — Accommodation Agent (Member 3)

**Paths:** `agents/accommodation`, `providers/accommodation`, own tool handler, `tests/accommodation`, `frontend/src/features/accommodation`. **Dependencies:** F02/F03, catalog read port; SerpApi rights required before live use.

| Issue | Definition of done |
|---|---|
| AC01 — Hotel search and real catalog fallback | Match city and stay context, preserve date/party/room uncertainty, prefer supported stay total, no extra nights multiplier; validate rate basis and tax status. Static real property remains usable with unknown price/occupancy. Fixtures for stay total vs nightly, currency mismatch, missing location/availability, timeout. |
| AC02 — Agent and MCP handler | Typed scoped search and decision; select only grounded property IDs according to preference and known prices. Dated discovery waits for flight-derived stay when selected; revalidate date and exact party/room quote scope. T16/T17; no invented room availability. Bounded fallback to permitted static catalog; tests. |
| AC03 — Stay results panel and evidence | Real identity/location, nights/room context, known vs unknown rates/fees and permitted source link. Approved bounded live retrieval and sanitized evidence. Optionally add cheaper-stay edit with existing candidates only after M10 core. |

### SI — Sightseeing Agent (Member 4)

**Paths:** `agents/sightseeing`, `providers/sightseeing`, own tool handler, `tests/sightseeing`, `frontend/src/features/sightseeing`; reviewed catalog import/manifests. **Dependencies:** F02/F03, approved OSM/airport/city catalog provenance; Tavily rights for optional enrichment.

| Issue | Definition of done |
|---|---|
| SI01 — Local real catalog and scoped enrichment | Reproducible small licensed import with manifests, attribution, dedup and coordinates. Rome-first coverage; own early SQLite catalog seed, OurAirports OPO/FCO lookup and separately verified IANA zone mapping (T21). Provide local airport/city lookup data to lead; fixture tests can start before provider approval. Bounded official-source enrichment via Tavily if approved; no invented opening hours/admission. Fixtures and deterministic import/query tests. |
| SI02 — Agent, daily itinerary and MCP | Deterministically bind assigned interest/pace lookup, real MCP, LLM selects validated candidates, creates suggested daily slots; enforce known hours, temporal windows and overlaps; flexible unverified first/last days. Selective revise after late flight without repeating search; changed-interest patch support. Tests for late arrival and no feasible visit. |
| SI03 — Itinerary panel and evidence | Day-by-day results with timing uncertainty, source links, cost and missing fields. Approved real-source retrieval and sanitized evidence. Optional Leaflet map with real coordinates and attribution only after core is green. |

### CO — Coordinator / integration (Lead)

**Paths:** `application`, `agents/coordinator`, `runtime`, common validation, `api`, workspace form/chat, integration tests. **Dependencies:** F05 + domain modules.

| Issue | Definition of done |
|---|---|
| CO01 — Full planning and validation | Real task assignment, only selected agents, independent discovery within shared quotas, collection/composition, candidate integrity, actual time/location dependencies, one selective replan. Deterministic budget normalizer and final validation. T01–T11, T13. |
| CO02 — Bounded chat revision | Changed sightseeing interests first; typed intent, base version, reuse, preserve unaffected flight/stay, recompute costs; unsupported edits clear, failed revision leaves old plan. T12. |
| CO03 — Integrated browser and failure behavior | Generated canonical contracts consumed by all panels; actual SSE events, partial/failure/expiry/replay and no duplicate run. Test full fixture flow through browser, not old standalone three-card UI. T14/T15/T19/T20 and integrated failure injection. |
| CO04 — Real academic gate | With current approved terms/quota, reconcile Groq, validate pacing and authorize exact live workload; run covered trip with all four real LLM agents, actual source retrieval in each domain, real MCP, grounded usable output; capture sanitized runtime/source evidence, costs, IDs and timing. G02/G03/G06. Do not repeat unnecessarily. |

## 5. Release validation and optional priorities

| Gate | Required owner/evidence |
|---|---|
| G01 Functional coverage | Lead checks all M01–M17 with domain owners; approved deviations only. |
| G02 Real multi-agent system | CO04 with each domain owner, actual full live run; fixture never substitutes. |
| G03 Cooperation | Recorded cross-agent dependency and selective revision, preserved IDs and no unnecessary search. |
| G04 Integrity | All hard validation and money/time/source reference tests pass; zero invalid accepted facts. |
| G05 Resilience/limits | Injected timeout/quota, partial result, retries/caps, no duplicate execution. |
| G06 Zero cost | Current free-only policies, human dashboard/cost checks; no-key CI/demo. |
| G07 Quality/reproducibility | Green release CI, second teammate clean product setup, demo/browser and secret/licence checks. |
| G08 Delivery | English README, accepted scope/architecture/ADRs, evidence, presentation; course requirements confirmed, all members explain work. |

Test coverage map: F02/F04 T03/T07/T08/T14/T15; F03 T09/T10/T11/T13; FL/AC/SI adapter tests for every source; CO01 T01/T02/T04/T05/T06/T07/T08/T09/T10/T11/T13; CO02 T12; CO03 T14/T15 and UI. Tests assert actual behavior, not a fixture final response. Use pytest and typed fixture tests as default. Browser smoke and independent setup on product release commit. Evaluate selected model on representative actual contract tasks when free budget allows, record planned/attempted/passed with failures; do not claim original benchmark pass or 95% reliability from tiny samples.

Only S01 basic map and S02 rights-permitted JSON/browser print are active optional targets after Must is stable. Necessary catalog seed, core browser checks, basic UI and safe runtime cancellation remain foundation/core work. Defer S03–S10 enhancements (including secondary provider, restart recovery, Docker and expanded coverage) and all Could items until capacity and gates permit. No public hosting. Prioritize project goals and coverage, not number of libraries.

Additional targeted regression ownership: T16 lead + accommodation + sightseeing; T17 accommodation; T18 lead runtime; T19 lead API; T20 lead + all domain owners; T21 sightseeing/catalog owner. F02 validates domain fields, enum serialization, fact paths, bounded shapes, panel props derived from generated types. F03 admission uses actual proposed prompt sizes and verified account policy before live use, not observed average usage. All evidence tests are planned, not executed.

## 6. Team issue and AI implementation workflow

The Tech Lead selected a public development repository and created the initial backlog. Publish reviewed material only after course and data-sharing approval. Use protected main if available, short branches such as `feat/fl-01`, focused PRs with one human review and green CI. Shared contract/policy changes require lead approval. No force-push shared history, no secrets, no raw offers, no paid operations. Verify dependency and data rights before publish. Each teammate documents code decisions and can demonstrate their own tests. Arrange review backup; defer breaking changes until shared review is available.

Every issue contains ID, owner, allowed paths, dependencies, contract version, acceptance tests, out-of-scope work, evidence and DoD. For the first implementation prompt (after approval), substitute the actual issue text and paths into this template:

```text
Implement only issue [ID/title] in your dedicated branch. Read AGENTS.md,
approved MVP_SCOPE.md, ARCHITECTURE.md, accepted ADRs and CONTRACTS.md v1.
Allowed paths: [exact paths]. Dependencies and acceptance: [issue text].
Use the canonical types and scoped provider/tool ports; do not change shared
contracts or dependencies without review. Keep code/tests/docs in English.
Implement the smallest complete vertical slice. Start with deterministic
fixtures and tests. Run relevant unit/contract/integration checks offline.
Do not inspect secrets, execute authenticated provider requests, enable billing,
use paid tools, fabricate evidence or add unrelated features. Return actual
commands, results, limitations, changed files and a concise PR summary.
If a contract or source-policy conflict blocks the issue, report it rather than
silently inventing a replacement. Human review and CI before merge.
```

This is a reusable task template, not blanket authorization for every work package. The architecture and local offline foundation are approved; use a scoped prompt for the current task and confirm owners before assignment. Live evaluation is a separate human-run approval with verified caps and reconciled usage.
