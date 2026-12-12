# Travel Planner — Architecture v1.0

**Status:** Accepted design baseline for offline foundation on 2026-12-12. Derived from Draft 2 after independent critique. See APPROVAL.md and REVIEW_DISPOSITION.md. Not a live-provider or release approval.

**Baseline:** Original MVP and technical spike protocol (archived locally; see TECHNICAL_SPIKES.md); evidence lab `3f996f2da967cee54ee6e893f2180b20253f3268`. See AUDIT.md, CONTRACTS.md and ADRS.md. All code, UI, documentation and tests in English. EUR 0 additional expenditure; no dedicated GPU. Delivery 2027-01-14.

## 1. Product and architectural goals

Build a single-destination travel planner with one LLM coordinator and three LLM specialists (flights, accommodation, sightseeing) retrieving actual service data. The coordinator assigns tasks, collects validated results, resolves dependencies and composes a final plan. Real MCP is a deliberate release requirement. The system also provides a labelled no-key demo, an anonymous workspace, deterministic budget/validation, actual execution events and at least one bounded natural-language revision. The minimum release is M01–M17 and G01–G08, not the lab scenario. Map and export remain Should; variants Could. No booking, accounts, paid fallback, distributed infrastructure or mandatory cloud hosting.

## 2. System boundaries

```mermaid
flowchart TD
  U[Traveler / reviewer] --> UI[React + TypeScript workspace]
  UI -->|REST commands and results| API[FastAPI]
  API -->|SSE actual run events| UI
  API --> S[Planning service / run store]
  S --> R[Bounded asyncio runtime]
  R --> C[LLM coordinator]
  C -->|Validated assignments| F[Flight agent]
  C -->|Validated assignments| H[Accommodation agent]
  C -->|Validated assignments| A[Sightseeing agent]
  F --> M[MCP client / scoped dispatcher]
  H --> M
  A --> M
  M -->|Local stdio| MS[Modular read-only MCP server]
  MS --> P[SerpApi adapters]
  MS --> O[SQLite licensed catalog]
  MS --> T[Tavily enrichment]
  F --> V[Shared candidate state / validators]
  H --> V
  A --> V
  V --> C
  C -->|Compose IDs / bounded revision| V
  V --> S
  R --> L[Shared inference adapter + quota policy]
  L --> G[Groq GPT-OSS 120B]
```

This is a logical diagram, not multiple deployed services. One local backend process owns the session/run lifecycle and orchestrates agents; retain one MCP child process per admitted run, with bounded startup, cleanup and reap on cancellation/crash. Reserve provider-specific source allowances in the parent and enforce each in the child before dispatch. No shared long-lived MCP service needed initially. A backend-wide admission/resource policy limits concurrent runs and outbound attempts. Frontend development uses a Vite proxy; release-style local launch serves the built UI from the backend on loopback. The MCP server is not externally exposed. Inference traffic originates in the reviewed backend adapter, source traffic in authorized tools; both share resource authority. No provider-native arbitrary web tools or direct model network access.

## 3. Technology selection

| Layer | Accepted direction | Evidence / qualification |
|---|---|---|
| Python | Python 3.12 line + uv, one product backend lock | SPIKE-03 and integrated API worked on 3.12.16; SPIKE-05 also worked on 3.14.10. Choose 3.12 for first product lock; validate teammate platform. |
| Agent framework | PydanticAI Slim + asyncio, typed decisions | ORCH-01–09. No second framework needed. Tested PydanticAI Slim 2.81.0; framework-specific objects stay internal. |
| MCP | Official Python SDK 1.30.0 (tested v1 API, bundled FastMCP), stdio | Actual list/call/result, lifecycle. No separate FastMCP dependency unless justified. |
| Inference | Groq `openai/gpt-oss-120b`, explicit context, separated strict structured outputs | Grounding probe + live ORCH. Provisional, not full benchmark winner; no live fallback enabled. |
| Backend | FastAPI + Pydantic + Uvicorn; HTTPX where useful | Tested FastAPI 0.168.0, Pydantic 2.14.4, Uvicorn 0.56.0. Python lock must prove compatibility again. |
| Frontend | React + TypeScript + Vite; npm lock; simple CSS/components initially | Standalone WEB tests. Tested React 19.3.1, TS 5.9.3, Vite 8.4.2, Node 22.23.1/npm 10.9.8. No large UI library needed for core. |
| Contracts | Pydantic domain models; generated OpenAPI TypeScript; separate generated SSE schema/type | WEB-02 and integration limitations. One canonical source, not hand-maintained duplicates. |
| Storage | SQLite for licensed local catalog; bounded in-memory active run/plan store | Catalog SQLite is proposed, not tested in supplied reports; run-state pattern validated. Durable permitted session recovery later (S07). |
| Maps/export | Leaflet candidate; browser print + permitted JSON snapshot | Should only; tile terms, attribution and marker/failure tests pending. No new routing service. |
| Quality | pytest, Ruff, mypy (one Python type checker), ESLint + tsc, Playwright smoke, GitHub Actions | Test frameworks/build demonstrated separately; product lint/CI still to implement. |
| Delivery | Locked native setup first; Docker Compose optional after core | Clean API snapshot passed locally; full teammate product reproduction still required. |

Versions above are observed in reports, not a claim about latest releases or a security endorsement. Reuse compatible versions where practical; resolve a single uv.lock and package-lock.json and verify a clean install. Do not copy lab's two-lock overlay into the product. Review licences and known vulnerabilities before release. Dependency changes require review.

## 4. Module layout and ownership

```text
travel-planner/
  AGENTS.md                  # production guidance after approval
  README.md
  .env.example               # variable names only; secrets outside Git
  .github/workflows/ci.yml
  docs/                      # scope, accepted decisions, contracts, evidence
  backend/
    pyproject.toml
    uv.lock
    src/travel_planner/
      domain/                # common models, source evidence, money, statuses
      application/           # planning service, revisions, orchestration, validation
      agents/
        coordinator/
        flights/
        accommodation/
        sightseeing/
      providers/
        inference/           # Groq adapter + fixture model
        flights/             # SerpApi flight normalization
        accommodation/       # SerpApi hotel normalization + catalog fallback
        sightseeing/         # catalog + Tavily normalization
      mcp/                   # server, client, tool registry and argument policy
      runtime/               # shared admission, counters, deadlines, events
      storage/               # catalog repository, run-store interfaces
      api/                   # FastAPI handlers, session and idempotency
    tests/                   # unit, contracts, integration, fixtures, offline flow
  frontend/
    package.json
    package-lock.json
    src/
      api/                   # generated types + HTTP/SSE client
      workspace/             # form, run status, chat, plan shell
      features/{flights,accommodation,sightseeing}/
    tests/
  data/                      # manifests/import instructions; actual data ignored by default
  scripts/                   # reviewed setup, source imports, live evaluation
```

Dependencies flow from API to application, application to domain and ports, adapters implement ports. Domain imports no FastAPI, PydanticAI agent objects, MCP SDK, HTTP clients or storage implementation. Provider-specific objects and secrets never enter public contracts. Domain owners work on their own agent/provider/tool handlers/tests/UI slice; lead owns common interfaces, coordinator/runtime, API and event semantics. All specialist tool registration changes use the shared registry with review. Prefer explicit functions and small typed ports over an abstraction hierarchy.

## 5. Runtime behavior

### 5.1 Planning flow

1. Validate input, resolve supported city and optional origin/destination airports with licensed local lookup. Seed OPO/FCO and Rome; verify IANA zones separately. Clarify ambiguity before paid-capable work. Demo fixture dates are permitted only in demo mode.
2. API admits one live run at a time under a shared, reviewed free-only budget. Allocate run ID, ownership and idempotency atomically. Unselected domains do not execute. Check deadline including tool dependencies and reserve composition capacity.
3. Coordinator LLM produces typed assignments/objectives for exactly selected specialists. Runtime validates immutable trip context and action permissions.
4. Each specialist executes its scoped discovery through real MCP. Construct arguments in code from TripContext, effective constraints and validated task preferences; no separate LLM call just to copy known parameters. Flight and attraction discovery may overlap. If flights and accommodation are selected, the dated stay search waits for validated flight selection (or explicit unknown-timing outcome); when flights are omitted, use user dates/known user times. Local catalog discovery may overlap where independent.
5. Each requested specialist uses real LLM inference to select authorized IDs, rank candidates or propose itinerary slots. Validate outputs deterministically. Sightseeing may produce a provisional draft when flight constraints are not yet known, but never accept a known conflict. Every specialist actually retrieves data and makes a substantive LLM decision; deterministic parameter binding is not replacement of specialist inference.
6. Validate selected flight/visit windows, effective hotel dates and quote coverage, geography and budget. Reuse valid candidates first. A conflict can trigger one LLM-directed selective replan cycle, with affected domains only, no unneeded search and unaffected valid IDs preserved. Incompatible dated hotel quote becomes ineligible for budget; re-query only if justified and authorized, otherwise partial. If no safe correction remains, omit invalid selections and retain valid partial results.
7. Coordinator makes typed composition decision over validated selections. Code computes costs, checks final constraints and policy/expiry, and commits result/status and one terminal event together. If no composition capacity remains, return independently validated partial results, not a composed success.

Normal full path target: 1 coordinator assignment + 3 specialist decisions + 1 coordinator composition = **5 model calls**. Single-specialist replan may add up to two (resolution and revision) -> 7; multiple affected domains can require more, subject to the 12-call absolute cap and one replan cycle. These are design targets, NOT measured performance. Each selected specialist uses its real MCP search; internal source requests counted separately. No unnecessary model lookup-intent request. T01 proves call graph and actual agent/tool behavior with fixtures; G02 remains live and full-domain. T04/T16 prove dependency and quote invalidation.

### 5.2 Revision

First supported chat edit: change sightseeing interests (M10). Interpret bounded user text as a typed patch. Validate allowed interests and base plan version. Keep flight/stay selections unchanged unless the authorized edit actually requires a documented dependency update; for this first edit, only sightseeing and derived budget change. Reuse existing candidates if sufficient, else one scoped search subject to budget. Commit a new plan version only on validation; on failed edit keep old version. Reject unsupported/ambiguous intents or stale base versions. Cheaper accommodation is the next Should edit and may reuse permitted candidate data. No unrestricted chatbot or full regeneration disguised as a small revision.

### 5.3 Budget and temporal constraints

Use decimal/minor-unit arithmetic, never binary floats for money. Only normalize a supported basis with correct party/room/night multipliers. Keep quote amount, original currency, basis and inclusions separate from derived total. Unknown cost is not zero; distinguish explicit free from unknown. No FX provider required initially: separate currencies if no identified dated conversion. Soft budget warns about overruns; known comparable subtotal is not full trip cost. Preserve known partial results and stop budget optimization once no useful authorized alternative exists. Use offset-aware flight timestamps and destination-local itinerary dates; handle overnight arrival, check-in/out, actual hotel nights, known opening windows and overlaps. Label duration/transfer assumptions; do not present invented opening hours, route times or prices. For no flight, use user-provided times or flexible first/last days; no invented hotel location for geographic grouping.

## 6. Data strategy and rights

| Domain | Primary | Degradation and restrictions |
|---|---|---|
| Flights | SerpApi Google Flights; bounded outbound plus return lookup for complete itinerary | Validate date/airport legs and price semantics; two matched return alternatives in SPIKE-01 were not two independent outbound searches. Do not redeem booking tokens. Outbound-only price not a total. Unknown/partial or approved indicative source, never fabricate schedules. |
| Accommodation | SerpApi Google Hotels + licensed static OSM properties | Prefer dated stay total where available; per-night only with valid normalization; unknown taxes, occupancy and availability explicitly marked. Static properties have unknown dynamic rates unless independently supported. |
| Sightseeing | Licensed OSM catalog + bounded Tavily basic enrichment/official sources | Real entity identity/location; opening/admission only if supported. Flexible slot when unverified. No bulk acquisition or unsupported time-specific claims. |
| City/airport | Real licensed lookup; Rome + FCO demonstrated, add required origin/other resolution data | Verify local dataset identity, time zone and airports; do not assume entire world coverage. Additional GeoNames/other sources conditional on rights and import validation. |

SQLite catalog is built by a reproducible small import from approved releases; maintain source manifests (version, licence, attribution, bounds, hashes, transforms). Separate source datasets/derived databases where appropriate; no planet import or public redistribution by default. Overpass and Overture are unvalidated paths, not runtime dependencies. Tavily search produces leads, not automatic confirmation of future opening hours; validate source linkage and field evidence.

Per provider maintain a current policy record: free tier/account eligibility, permitted model/endpoint, approved use, geography, quota windows, display, persistence/export, attribution, review date and owner. No dynamic payload persistence by default. Allow temporary in-memory display/revision only when actual terms permit that lifetime; otherwise discard or block capability. A provider returning HTTP 200 is not permission to store, redistribute or imply live inventory. Approve source-to-model transfer separately from display, transient retention, revision reuse and export. Reproject permitted facts on every plan read, revision and export; expired/restricted inputs invalidate derived values and budget coverage. Browser state must stop displaying expired data; no claim that copying/printing displayed facts can be technically prevented. Raw responses, keys, booking tokens and account metadata never enter repository, frontend or public reports. Source fields and provenance survive normalization, but public URLs must be safe and authorized. No new live source until human approval.

## 7. Resource, cost and latency policy

Keep proposed MVP caps: 12 model attempts/full, 6/revision; 12 tool attempts/full, 6/revision; max one automatic replan; initially at most one in-flight model request (increase to two only after validation), at most one bounded recovery if explicitly enabled; disable SDK hidden retries or count them. First product live evaluations have zero retries. External attempt timeout 15 s, global baseline 90 s, target about 30 s (not SLA). Shared atomic reservations include model, logical tool and physical external source calls (one MCP invocation may make multiple source calls). Enforce full/revision ceilings of 12/6 logical tool attempts and 12/6 physical source attempts separately, with stricter per-provider credits/rate caps; report both counters, no hidden requests. These are proposed product caps, not provider entitlements. Track provider searches/credits separately; retries and uncertain sends count. One live run and one local live operator/account authority initially. Persist minimal non-secret accounting/reservations in an authoritative local ledger separate from source payloads, with exclusive ownership/locking and explicit handoff from the existing lab ledger. An uncertain or crashed attempt remains spent until human reconciliation. Do not copy/reset the ledger when creating the product repository. Do not split quotas across keys or duplicate the authoritative ledger. Every enablement uses fresh account snapshot, expiry, stricter actual rate limits and conservative headroom. Unknown reset does not replenish quota automatically.

**Critical foundation test:** existing spike pacing admits only two 2,000-token reservations per 4,000-reserved-token minute. Do not transfer that policy blindly. Use compact stage-specific schemas, bounded candidate lists, and a defensible upper-bound estimator including serialized prompts, schemas, template overhead and max generation/reasoning. Validate token estimation against reported usage and adversarial size tests; stop on underestimated or missing/unsafe accounting. Reconcile rolling-window usage only according to verified provider semantics, not simply subtract actual usage from outstanding reservations. Count uncertain requests conservatively. Five calls still need at least 120 s at the old flat pacing; seven need at least 180 s. The observed mean 289 tokens/call is not a reservation bound. Use injected-clock simulation with real serialized stage sizes, source/transport/cleanup time budgets, normal and replan critical paths, and verified policy to assess admission within 90 s. A serial seven-call worst case at 15 s per attempt already exceeds 90 s before tools; choose bounded stage deadlines and partial termination rather than promise all worst cases fit. Admit only safe runs; distinguish deterministic scheduling feasibility from a live latency guarantee. If the measured/verified model quota cannot support it, present a documented trade-off (fewer unnecessary calls or explicit approved deadline change). Never silently loosen rate limits, skip required agents, or present 360 s lab exception as product baseline. Distinguish queue/pacing, transport, MCP and total time in events; show waiting reason without fake progress percentages. Historical Groq reconciliation and current account/terms verification precede live product calls.

## 8. Web, state and events

Single backend worker. Anonymous unguessable session cookie (HttpOnly, SameSite; Secure when served over HTTPS), ownership checks for every run/plan, origin/CSRF checks for mutating routes, loopback default. API owns idempotency and run UUID. Same session+endpoint/plan+operation key+normalized request returns same run before revision-lock checks; different input conflicts. Atomically claim per-plan active revision and check base version before any new work. Release claim on every terminal outcome. Keep idempotency records/tombstones until session expiry; refuse new work at capacity rather than evict an accepted operation and duplicate it. SSE subscribers attach to existing execution, do not start work. One sequenced event log per run; replay from Last-Event-ID and one terminal event. Store terminal result/status atomically with terminal event and expose a sanitized typed failure even for pre-run exceptions. See CONTRACTS.

Start with bounded in-memory active sessions, plans/candidates and run events. Proposed defaults: 60-minute idle / four-hour absolute session limit, capped by provider-specific allowed retention; 256 events/run including terminal slot, small bounded active run count and candidate caps, expired result clearly unavailable. Never persist restricted offers by default. Restart recovery is not a Must: return unavailable/expired instead of implicitly rerunning. SQLite holds licensed static catalog; persistent run store optional S07 and only stores permitted data. No worker cluster, external broker or event-sourcing platform. Export (Should) uses validated permitted snapshot and browser print, no inference. Map (Should) uses known coordinates and approved tiles, attribution, no invented routes; tile failure does not break plan.

## 9. Reliability, security and testing

Separate explicit `demo` (scripted model + synthetic data + real local MCP/events) and `live` (real inference and approved real sources) configuration. Demo safe default when not configured; no silent live-to-synthetic substitution. Offline standard tests inject provider clients, run real local MCP and enforce no external network. Live evaluations human-approved, separately invoked and recorded with model, mode, Git/runtime versions, source references, usage and timings. Keep no private reasoning or raw model/provider payloads. Scope tools by assigned domain; validate arguments and allowed endpoints before dispatch; sanitize external text/URLs and enforce schemas after retrieval. Do not expose shell, SQL, arbitrary network or filesystem operations to LLMs. Test untrusted-content injection, malformed model output, candidate ownership, expiry, cancellation and quota failures.

Use shared fixture cases T01–T15 plus targeted T16–T21 (CONTRACTS.md), contract tests for every provider adapter, full-flow four-agent fixture test, generated OpenAPI/SSE check, browser core journey, and no-key CI. G02 requires all three real specialists, real retrieval in each domain, and actual MCP in one real run; a lab trace cannot substitute. G07 requires independent product release setup and CI; lab REP-03 helps but does not replace release reproduction. Preserve historical failures and separate evidence modes. All Must before optional features.

## 10. Reuse strategy

Review and port SPIKE-01 normalization, redaction, manifests and test cases; SPIKE-02 conservative accounting/transport principles and negative cases; SPIKE-03 typed intent/selection, MCP lifecycle, failure isolation and replan; SPIKE-04 idempotency, session checks, SSE replay and generated types. Port useful tests, not exact fixed fixture contracts or multi-worktree environment/ledger paths. The current integration adapter and temporary combined environments are not production interfaces. Revalidate each migrated piece in one product lock and canonical contract. The human has approved offline foundation. Start with F01 and the minimum F02 domain slice, then review the executable contracts before broader implementation. Live work remains gated by APPROVAL.md.
