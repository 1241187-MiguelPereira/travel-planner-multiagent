# Shared contracts — version 1 design baseline

**Status:** Draft 2 design specification accepted for offline foundation on 2026-12-12 (APPROVAL.md). Wire-contract freeze and executable validation are pending. Not executable JSON Schema or a frozen interface yet. The foundation implements these contracts as strict Pydantic models and generates/validates client types. Any deviation requires an explicit contract review before domain owners implement against them.

## 1. Common conventions

- Wire names: snake_case, JSON; `schema_version: "1.0"` on top-level request/result/event envelopes. Dates are `YYYY-MM-DD`; instants are ISO 8601 with explicit offset; local itinerary dates use a verified IANA destination zone. Never attach an arbitrary offset to a source timestamp. Unknown timestamps are null with a warning.
- IDs are opaque stable strings within their declared scope. Run UUID allocated once by API; plan ID stable across revisions; version positive integer incremented on accepted revision. Candidate IDs are immutable within a plan's permitted candidate set and are never interpreted as URLs or external booking IDs. Source identifiers may be restricted and remain internal where necessary.
- Use strict models, forbid unexpected keys for requests/model outputs, validate cross-field relationships separately. Enum families intentionally retain uppercase provenance/warning codes and lowercase wire lifecycle/decision values; never normalize implicitly. Proposed shared bounds: opaque IDs 1–128 printable ASCII, normal text 1–200 chars, URLs <= 2048 chars with approved schemes/hosts and no secrets, preferences/revision message <= 500 chars, warnings <= 32, evidence references <= 32 per record; explicit smaller stage-specific prompt budgets enforced before inference. No silently truncated required facts. `null` means unknown/not applicable, not false/zero. Lists are bounded and IDs unique in their declared scope. Public output contains only permitted normalized facts.
- `Mode = demo | live`. Demo models and facts are synthetic, local MCP/events actual; live inference and real sources only. A real plan can include cached/static/estimated/unknown facts, never synthetic offers. Keep execution mode and source evidence distinct.
- `Component = flights | accommodation | sightseeing`. `ComponentStatus = success | partial | no_match | unavailable | not_requested`. `RunStatus = queued | running | completed | completed_with_warnings | failed | timed_out | cancelled`. The first two are nonterminal; all others terminal. Lifecycle/status enums are case sensitive. No experimental PASS/FAIL/BLOCKED as the public run enum.
- `Warning = {code, component|null, message}`. Stable codes enable UI; human-readable English message must not include raw exception, secrets or internal reasoning. Examples: `PRICE_UNKNOWN`, `AVAILABILITY_UNKNOWN`, `UNVERIFIED_HOURS`, `BUDGET_INDETERMINATE`, `BUDGET_EXCEEDED`, `LATE_ARRIVAL`, `QUOTA_EXHAUSTED`, `SOURCE_UNAVAILABLE`, `UNSUPPORTED_PREFERENCE`, `DEADLINE_EXCEEDED`, `DATA_EXPIRED`.

## 2. Request and resolved context

### TripRequest (public form)

| Field | Type / constraints |
|---|---|
| schema_version | literal `1.0` |
| mode | Mode; live only if enabled and eligible |
| destination_city_id | nonempty resolved catalog ID, not arbitrary name; search/selection UI resolves city/country before submission |
| start_date, end_date | valid destination-local calendar dates; 2–14 inclusive days; live start today/future at destination; fixed historical fixture exception demo only |
| components | nonempty unique list of Component (max 3) |
| origin_airport_code | nullable verified IATA code; required for flights, otherwise absent/null |
| destination_airport_code | nullable verified airport for city; if flights selected resolve one explicitly, ask user if ambiguous; no silent substitution |
| adults | integer 1–4, default 1 |
| rooms | integer 1–4, default 1 when accommodation requested; null otherwise; no confirmed occupancy implied |
| budget | Money or null; positive total-party amount; soft; EUR default |
| interests | unique bounded list from `culture, history, food, nature, other`; empty means no explicit filter; other may need clarification |
| stay_preference | `budget \| standard \| comfort \| central \| any` or null |
| pace | `relaxed \| balanced \| busy`, default balanced |
| arrival_time, departure_time | optional local datetime (offset validated) when flights not requested; otherwise not used to override source flight times |
| preferences_text | optional bounded string (proposed max 500 chars); untrusted, not tool instructions |

`InterestCategory = culture | history | food | nature | other`; request interests and normalized attraction categories use this enum (unknown source category maps to other without inventing meaning). `GeoPoint = {lat: finite number in [-90,90], lon: finite number in [-180,180]}`.

Example valid shape (IDs illustrative, not verified production catalog IDs):

```json
{
  "schema_version": "1.0",
  "mode": "demo",
  "destination_city_id": "fixture_rome",
  "start_date": "2027-02-12",
  "end_date": "2027-02-16",
  "components": ["flights", "accommodation", "sightseeing"],
  "origin_airport_code": "OPO",
  "destination_airport_code": "FCO",
  "adults": 1,
  "rooms": 1,
  "budget": {"amount": "450.00", "currency": "EUR"},
  "interests": ["culture"],
  "stay_preference": "budget",
  "pace": "balanced",
  "arrival_time": null,
  "departure_time": null,
  "preferences_text": null
}
```

`TripContext` is the normalized, immutable internal record built by code: original validated request; verified city/country/zone; resolved airport codes and source refs; explicit `outbound_departure_date` (origin-local) and `return_departure_date` (destination-local), defaulting to the submitted date labels. They are search dates, not promises of arrival dates. If a valid selected flight arrives overnight, derive effective available visit window and hotel dates from actual arrival and departure; show shortened/changed stay and warnings. `EffectiveStay = {check_in: date|null, check_out: date|null, nights: int|null, timing_status: checked|assumed|unknown, flight_candidate_id: ID|null, warnings: Warning[]}` is derived state, not a mutation of a hotel candidate. Known dates require check_out > check_in and nights equal the date difference. If no valid overnight stay remains, accommodation is unavailable/partial with reason, never an invented booking. Dated accommodation discovery waits for the selected flight when requested; unknown timing uses explicit labelled requested-date assumptions, not confirmed compatibility. Do not silently search a different departure date. If timing is unknown, flexible visit windows and explicit assumptions apply. The model receives named fields, not compact `OPO-FCO / dates` prose. Invalid input or ambiguous identity gets HTTP 422/clarification before model or travel search. Catalog reads are local, not inference.

## 3. Facts, prices and source evidence

### Evidence record

`SourceEvidence` has `evidence_id`, `provider`, `source_ref` (safe permitted identifier or null), `source_url` (safe permitted URL or null), `retrieved_at`, `observed_at` (nullable), `dataset_version` (nullable), `kind`, `license_or_terms_ref` (nullable), `attribution` (nullable), and internal `policy_id` / retention metadata (`expires_at: UTC instant|null`, `model_transfer_allowed`, `display_allowed`, `retain_allowed`, `revision_reuse_allowed`, `exportable`: booleans derived from approved policy). Null expiry means only an approved non-expiring permission, never unknown unlimited retention. Unknown permission defaults false. Keep internal policy flags out of public evidence unless a safe derived restriction is needed. `kind = LIVE | CACHED | STATIC | ESTIMATED | SYNTHETIC | UNKNOWN` retains the MVP vocabulary. LIVE means retrieved in this run, not necessarily fresh inventory; `observed_at` conveys age when available. ESTIMATED requires a source/method reference and uncertainty. Unknown source fields have no fabricated reference. Provider data-use policy, not the LLM, controls public projection, retention and export. Never send provider tokens or secret-bearing URLs.

Each record carries `field_evidence: map<FactPath, list<evidence_id>>`. FactPath is a closed per-domain schema vocabulary: identity/name, address, coordinates, category, price amount/currency/basis/coverage, availability, occupancy, applicable hours, and segment-indexed departure/arrival/airport fields validated against bounded segment lists. Foundation defines exact allowed paths against generated schema (reject unknown path or out-of-range index). Do not collapse different sources/permissions into one broad pricing or schedule group. Non-null factual leaves require applicable evidence; derived facts refer to permitted inputs. An explicit source-less unknown is acceptable; non-null source facts must point to a compatible evidence record. Derived planning fields are marked derived/estimated and refer to their inputs or documented method. Do not duplicate raw provider objects as provenance. Candidate/evidence ownership is immutable after validation; changes require a newly retrieved observation or explicit derived result.

### Money and quotes

| Type | Fields and rules |
|---|---|
| Money | `amount: decimal string`, `currency: ISO currency code`; nonnegative finite, currency-aware precision. User budget strictly positive. EUR uses two decimal places. |
| PriceQuote | `kind: observed \| estimated \| unknown`; `amount: Money\|null`; `range: {low:Money, high:Money}\|null`; `basis: round_trip_party \| round_trip_person \| one_way_party \| one_way_person \| stay_total \| room_night \| admission_person \| admission_party \| unknown`; `inclusions` and `exclusions` bounded lists, `tax_status: included \| excluded \| unknown`; `evidence_ids`. Observed requires amount and supported basis; estimated requires defensible range and method; unknown requires null amount/range. Explicit free is observed 0, not unknown. |
| Availability | `confirmed \| unknown \| unavailable` with evidence. A live search price never establishes confirmed inventory on its own. |
| DerivedCost | comparable party total or estimated range with derivation, or null; original quote never overwritten. Only apply multipliers when units and scope support it. |
| BudgetSummary | `budget: Money\|null`, `known_subtotals: Money[]` grouped by currency, `estimated_totals` if defensible, `covered_components`, `missing_costs`, `excluded_costs`, `status: no_budget \| within_covered \| exceeded \| indeterminate \| estimated_within \| estimated_exceeded \| estimated_uncertain`, `known_overrun: Money\|null`, warnings. No false full-trip total. |

Normalize a matching round-trip party quote once; a one-way quote cannot count as full round-trip cost. A stay total counts once only for its actual room/party/stay coverage. `PriceQuote` additionally has `coverage: QuoteCoverage` with nullable `covered_adults`, `covered_rooms`, `check_in`, `check_out` and `scope` (`party`, `person`, `room`, `unknown`); any non-null count is positive and backed by evidence, not copied from the search request as a quote assertion. Exact effective dates and requested room/party scope (or explicitly verified scalable unit basis) are required for full covered cost. Occupancy availability is a separate fact. Unknown/mismatched scope never becomes a full party total. `room_night` x rooms x nights only if valid for all requested rooms/dates. Emit `OCCUPANCY_UNVERIFIED`/`PRICE_SCOPE_UNKNOWN` as appropriate. Unknown taxes/baggage/transfers/meals visible. Compare like currency or approved dated FX only; no LLM rate. Unknown other costs do not negate a known minimum overrun. `within_covered` applies only when all requested price scopes are covered by comparable known amounts and at or below budget; disclose excluded trip expenses even then. If the known comparable lower amount alone exceeds the budget, use `exceeded` and report minimum known overrun even with incomplete coverage. Otherwise missing or incomparable costs yield `indeterminate`; estimated statuses require a complete comparable defensible interval. Unknown totals are null/omitted, not zero. Validate all derived amounts deterministically.

## 4. Domain records and results

Each candidate has `candidate_id`, domain, `evidence_ids`, `field_evidence`, `price`, `availability`, warnings and only the permitted fields below. The API returns normalized public candidates; private provider handles stay within adapter and allowed lifetime. Proposed initial max 10 normalized candidates per specialist per search, with selection and truncation reason recorded; sightseeing can select multiple distinct attractions across the trip from authorized local results, subject to available slots and context bounds. Increase only with evidence, not unrestricted prompt expansion.

| Record | Domain-specific fields / invariants |
|---|---|
| FlightCandidate | origin/destination airport codes, outbound and return leg segments (each actual airport codes and offset-aware departure/arrival when known; nullable carrier/flight number), `completeness: round_trip \| outbound_only \| indicative`; price scope and availability separate. Require both matching legs for selected complete round trip. Indicative data explicitly partial; no invented schedule. |
| AccommodationCandidate | real property name, city ID, nullable address/GeoPoint, optional grounded amenities/rating, check_in/check_out query context, requested adults/rooms, nullable verified occupancy, rate coverage and unknowns. Static properties do not assert available stay. Query dates immutable; quote coverage separate from requested dates. `StaySelection = {candidate_id, effective_stay: EffectiveStay, rate_valid_for_effective_dates: bool, derived_cost: DerivedCost\|null}` on accommodation result; derive validity in code. If dates shift, exclude old rate from effective stay totals, emit STAY_DATES_SHIFTED, reuse only identity/location where permitted, and re-query once if authorized or return partial. Never prorate a mismatched stay total. |
| AttractionCandidate | real name, city ID, bounded normalized InterestCategory list, nullable GeoPoint/address (at least one verifiable location for accepted grounded attraction), nullable verified applicable opening intervals and admission quote, suggested duration only as labelled estimate. |
| ItineraryVisit | `candidate_id` referencing validated attraction, `local_date`, `suggested_start` / `suggested_end` nullable local time, `timing_status: checked_known_hours \| flexible_unverified \| estimated`, assumption/warning codes. These are suggested planning slots, not provider bookings or confirmed future hours. Check within effective available window and no known overlap; keep flexible when facts missing. |

`ComponentResult` is a discriminated union by component: `component`, `status`, `candidates`, `selected_ids`, `warnings`, `failure_code|null`; sightseeing additionally `visits`; accommodation additionally `stay_selection: StaySelection|null`. Flights/accommodation select at most one candidate each; sightseeing visits reference selected attraction IDs. `not_requested` has empty collections, no tool/model attempt for that component. `no_match` means successful search with no eligible match, not outage. `partial`/`unavailable` explicitly explain missing fields or service failure. Selected IDs must exist in the component's authorized candidate set; no fabricated placeholder hotel or attraction. `TravelPlan` contains `plan_id`, `version`, normalized public trip, three component results (including not_requested), `budget_summary`, `evidence`, warnings, creation timestamp and source expiry when applicable. Public `source_expires_at: instant|null` is the earliest finite expiry of currently projected facts (not blanket permission for other fields). Revalidate policy on read, revision and export, purge expired/disallowed facts from active candidates, derived costs and public projections. Never let a cached UI or replay re-expose them; event payloads contain safe operational metadata only. If an expired selected fact invalidates a plan, expose partial/warnings with recomputed budget or unavailable; preserve accepted version identity without pretending it is currently valid. Optional export is a server-authorized projection, not unrestricted client serialization; omit restricted fields and dependent derived totals, report bounded redaction paths/codes, no extra inference. Do not offer print/export of restricted data.

## 5. Agent and application contracts

The PydanticAI framework is an internal implementation detail. Shared ports express ordinary typed data; avoid framework-specific model messages in the domain or API. Proposed async interfaces (signatures conceptual):

```python
async def plan_trip(context: TripContext, control: RunControl) -> RunOutcome: ...
async def revise_plan(base: TravelPlan, patch: RevisionPatch,
                      control: RunControl) -> RunOutcome: ...
async def discover(task: SpecialistTask, context: TripContext,
                   constraints: PlanningConstraints, control: RunControl) -> CandidateSet: ...
async def decide(task: SpecialistTask, candidates: CandidateSet,
                 constraints: PlanningConstraints,
                 control: RunControl) -> SpecialistDecision: ...
```

`PlanningConstraints` includes effective stay (when requested), known/flexible destination arrival/departure windows, optional reference location, and validated cost constraints. It contains derived assumptions and warnings, not mutable source facts. `RunControl` carries run ID, deadline, cancellation, scoped tool authorization, shared budget and event emission; it never exposes secrets to an LLM. Domain owner implements deterministic discover and LLM-powered decide for one component. Discovery binds immutable context, validated assignment objectives and effective stay constraints to its scoped MCP tool; no model retyping known arguments. For three selected domains the normal path targets five model attempts (assignment + three decisions + composition). A one-specialist replan may add two; one automatic cycle and global 12/6 attempts remain hard caps. A coordinator task still drives actual search and each specialist makes a substantive LLM decision. `TaskPlan` (coordinator output) contains exactly one `SpecialistTask` for each selected domain, objective enum, bounded supported preference values and permitted dependency flags. Code supplies immutable trip context; coordinator may not change airports/dates/party/selected domains. `SpecialistDecision` includes component, status, unique authorized `candidate_ids`, `reason_code` (e.g. lower_cost, matches_interest, compatible_window, no_match, missing_data), `requires_new_search` only as a request (not permission), and typed proposed visit slots when applicable. A `ResolutionDecision` contains authorized affected components, action `reuse | revise | partial | no_change`, candidate references and reason code; at most one automatic replan. `CompositionDecision` refers to already validated selections, optional compatible alternatives and warning/reason codes; no new factual values. Application validates every ID, allowed action and constraint before applying; model output text cannot mutate source facts.

`RunOutcome` contains status, optional plan (or independently validated partial results), warnings/error, counters, and mode. It is returned only after deterministic validation. Expected provider/model/tool failures become structured component failures; unexpected exceptions become sanitized run errors. No raw exception or internal reasoning in public contract.

## 6. MCP tools and provider ports

One local read-only server; actual `initialize`, `list_tools`, `call_tool`, structured result and teardown. Each worker can access only its scoped tool, not arbitrary tool names. Typed intent is translated by deterministic code to validated arguments. Request routing is explicit; known immutable parameters are copied from TripContext, not re-inferred. A model-requested alternative cannot bypass authorization or global caps.

| Tool | Typed arguments |
|---|---|
| search_flights | origin_airport, destination_airport, outbound_departure_date, return_departure_date, adults, display_currency |
| search_accommodation | city_id, check_in, check_out, adults, rooms, display_currency, approved stay_preference |
| search_attractions | city_id, interests, bounded result limit, optional approved local area constraint |

No arbitrary query strings/URLs exposed to model; Tavily enrichment constructed by the approved adapter from known real candidate identity. Local data lookup is inside these tools, no SQL access. Tool result envelope includes `tool_id`, `component`, `status`, normalized candidates, evidence, warnings, `failure_code|null`, safe source usage counters. `ToolArgs` is a discriminated internal union of the three named tool argument shapes above, not an arbitrary payload. Tool execution uses a shared accounting authority: parent reserves logical tool attempt and provider-specific resource vector before dispatch. Use a typed internal call envelope `{run_id, call_id, deadline_remaining_ms, allowance: {serpapi_searches, tavily_credits}, args: ToolArgs}` accepted only from the reviewed local dispatcher; implementation may use explicit arguments or a verified SDK transport field, never an assumed `_meta` extension. Nonnegative integer allowance, unique call_id, fixed tool/domain binding. Bind to the parent-approved time window and per-provider pacing; never spend an allowance after its deadline. Duplicate call IDs cannot dispatch twice. Child atomically checks and reserves within its allowance before every source attempt, including return lookup/retry, and returns `{call_id, usage: {serpapi_searches, tavily_credits}, usage_complete: bool}` alongside normalized result. Reject over-allowance or mismatched call IDs. On timeout/crash/missing accounting retain full uncertain allowance, stop affected work and cleanly terminate/reap child; no automatic refund. Parent persists sanitized reservations before dispatch in the authoritative ledger. In demo allowance zero external calls; fixture tools use real local transport. For a tool doing two SerpApi searches, count both, not just one MCP call. No credentials in arguments, outputs or model prompt; server receives only the explicitly approved source credentials via reviewed process configuration, not the full parent environment or Groq key. MCP process cannot independently reset provider budgets. Abort child on deadline/cancel and account for uncertain sends.

Provider port returns typed results or structured failure codes (`timeout`, `quota_exhausted`, `invalid_response`, `not_eligible`, `unavailable`, etc.). No provider object crosses into domain. Inference adapter accepts allowed model ID, bounded structured prompt/schema, generation limit and shared reservation, returns validated response or error plus usage/latency; fixture adapter has identical semantics with zero external requests. Strict schema/native output is distinct from native function calling; don't claim protocol not used.

## 7. REST API v1 and session model

Proposed base `/api/v1`. Same-origin frontend, localhost-only default. Session cookie is opaque/HttpOnly; mutating routes enforce origin/CSRF policy. Authorization and idempotency checked before any run starts. Public ErrorEnvelope is defined below. Do not leak cross-session existence (404); 410 is for known own expired run or an evicted cursor on an owned stream. No silent regeneration.

| Method / path | Contract |
|---|---|
| GET /session | Establish/return anonymous session metadata, mode availability and expiry (not raw cookie value). |
| GET /cities?q=... | Local lookup for supported city IDs/country/zone, bounded query/response; ambiguity explicit. No remote geocoder auto-complete. |
| GET /cities/{id}/airports | Local verified destination airport options. |
| GET /airports?q=... | Independent local origin lookup by code/name/city; 1–80 chars, <= 20 results. Airport option: IATA, name, city/country, verified zone or explicit unknown, permitted evidence. Seed OPO/FCO and Rome; no claim of wider coverage until validated. |
| POST /runs | TripRequest + `Idempotency-Key`; HTTP 202 run view with run_id, status, mode, links. Repeated same normalized input+session+key returns same run; different input conflicts 409. Invalid input 422 before execution; admission failure 429/503 with safe reason. |
| GET /runs/{run_id} | Run view with status, counters, mode, optional terminal plan/partial result/error. Never returns another session's data. |
| GET /runs/{run_id}/events | SSE replay/live events; cursor semantics below. |
| POST /plans/{plan_id}/revisions | RevisionRequest + Idempotency-Key; 202 for a new bounded revision run. Validate ownership, base version and no conflicting concurrent update. |
| GET /plans/{plan_id} | Last accepted version while permitted, regardless of failed revision. |
| POST /runs/{run_id}/cancel | Optional S08 UI; safe cooperative cancellation port implemented internally; idempotent and terminal result preserved. |

### Run and clarification response shapes

These are field specifications for F02, not already implemented Pydantic classes. All envelopes have schema_version, required fields unless explicitly nullable, and no unknown fields. IDs use common bounds.

```text
ErrorEnvelope = {schema_version, code, message,
                 field_errors: list[{field, code, message}],
                 clarification: ClarificationPrompt|null, run_view_url: string|null}
ClarificationPrompt = {code, message, allowed_options: list[{value, label}]}
RunCounters = {model_attempts: int, tool_attempts: int,
               reserved_tokens: int, reported_tokens: int|null,
               source_usage: {serpapi_searches: int, tavily_credits: int}}
RunView = {schema_version, run_id, operation: plan|revision,
           status: RunStatus, mode: Mode, plan_id: ID|null,
           base_version: int|null, counters: RunCounters,
           plan: TravelPlan|null, partial_results: list[ComponentResult],
           revision_outcome: applied|no_change|clarify|unsupported|not_applied|null,
           clarification: ClarificationPrompt|null, error: ErrorEnvelope|null,
           warnings: list[Warning], links: {self, events}}
```

Counters nonnegative; reported_tokens null if accounting incomplete (not a false exact total). At most 3 component results, 10 clarification options, 20 field errors. Links are server-generated relative API paths. Nonterminal views have no final plan or revision outcome. `completed` initial runs require a validated composed plan; `completed_with_warnings` may contain a validated composed partial plan; independently validated partial results without a composition are not a successful initial run; partial independently validated results may be returned on failure/timeout/cancel or inability to compose, explicitly not a newly accepted plan. A `completed_with_warnings` initial run requires a composed plan with at least one usable component; if no composition is possible, use failed/timed_out/cancelled as appropriate and return only independently validated partial results. `clarify`/`unsupported`/`no_change` revisions complete without a new version, include clarification or warning and no new plan; failed/timed_out/cancelled revision has `not_applied`, preserves last valid version subject to rights. Applied revision exposes newly committed version. Error required on failed/timed_out, optional sanitized cancellation reason. Input clarification before run creation uses 422 with safe field errors and optional structured clarification. No ambiguous success claim.

`Idempotency-Key` required on both POSTs, 1–128 printable ASCII, missing/malformed 422. Scope by session + endpoint/plan ID + key; compare normalized body. Check ownership and existing idempotency first, then for new operations validate base version and atomically acquire `active_revision_run_id` and create run; distinct revision during active one -> 409 before model/tool calls. Same accepted key returns same run even if version changed; conflicting body -> 409. Hold key/tombstone until session expires, bounded capacity refuses additional work rather than prematurely evicting accepted operations. Terminal commit releases active revision guard on success/failure/timeout/cancel, with CAS and no duplicate mutation.

`RevisionRequest` has schema_version, `base_version`, bounded `message` (proposed max 500 chars); model maps to `RevisionPatch` with `action: change_interests | unsupported | clarify`, validated `interests`, optional clarification. No free-form arbitrary patch/JSONPath. Commit only after compare-and-set on base_version; stale/concurrent changes 409, last plan remains. Unsupported intent returns explicit no-change/clarification outcome. Flight and stay IDs remain stable for the first supported edit where still permitted/valid; expired facts require explicit new authorization for a different edit or no applied revision. The first interest-only edit cannot silently refresh flights/stays. Do not silently rerun unrequested domains. Recompute budget from same valid permitted facts. Revision has its own run ID and SSE stream, references plan ID/version; no reusing the initial execution ID.

## 8. SSE event contract

`RunEvent` fields: `schema_version`, `run_id`, `sequence` (integer starting at 1), `elapsed_ms` (monotonic relative to run start), `occurred_at` (UTC wall clock), `mode`, `kind`, `agent_id` (`coordinator|flights|accommodation|sightseeing|null`), `tool_id|null`, typed `detail` discriminated by kind. No hidden chain of thought, raw prompts, credentials, unapproved source payload or made-up progress. Generate JSON schema and TypeScript event union separately from REST, and runtime-validate incoming event payloads.

| Event kind | Minimal detail |
|---|---|
| run_started, mcp_ready, mcp_closed | requested components; actual transport and allowed tools for ready; no secret process args |
| tasks_assigned | authorized component/objective enums |
| agent_started, agent_completed, agent_failed | component status or sanitized error code |
| model_started, model_completed, model_failed | stage, attempt number, usage and duration if reported; no raw messages |
| tool_started, tool_completed, tool_failed | scoped tool ID, approved parameter summary or counts, safe status/failure |
| waiting_for_quota | bounded wait reason, optional estimate only if calculable; do not imply model actively inferring |
| dependency_checked | conflict code, affected component and permitted candidate refs |
| replan_started, replan_completed | affected components, preserved IDs if permitted, outcome |
| validation_completed | warning codes and validation outcome |
| clarification_requested | safe clarification code and allowed options |
| run_terminal | exact terminal RunStatus, result availability, error code if applicable |

Illustrative SSE frame (JSON line, not an actual run):

```text
id: 24
event: travel_event
data: {"schema_version":"1.0","run_id":"example-run","sequence":24,"elapsed_ms":1200,"occurred_at":"2026-12-12T12:00:00Z","mode":"demo","kind":"dependency_checked","agent_id":"coordinator","tool_id":null,"detail":{"conflict_code":"LATE_ARRIVAL","affected_components":["sightseeing"]}}

```

The runtime submits typed events to one authoritative run-store append function, which assigns sequence and preserves order; do not assign a second sequence in the HTTP layer. SSE `id` equals sequence; `Last-Event-ID` requests events strictly after that cursor. Optional heartbeat comments have no ID and no fake domain action. Frontend deduplicates by run ID and sequence; reconnect never invokes POST. Replay after terminal cursor yields an empty stream. Cursor absent means 0; non-integer/negative or above max_sequence -> 422. If cursor < oldest_retained_sequence - 1 -> 410 with typed error and safe run-view link; cursor == oldest_retained_sequence - 1 is valid. Known own expired run -> 410, unknown/other-session -> 404. No duplicate POST on reconnect. Check before stream headers; if stream later cannot continue, close and require status/reconnect without starting a new run. Maintain bounded log (256 including terminal slot); never silently drop sequence or replay restricted facts. If history is truncated by explicit policy, use the same gap rule. Store terminal result/status and final event atomically under one run-store lock; exactly one terminal event for normal/partial/failure/timeout/cancel, including infrastructure failure before runner starts. Subscriber disconnect does not cancel run. Event limit proposed 256 per run, reserve terminal slot; stop/compact only by explicit policy, no silent missing sequence. Test terminal race, session isolation, duplicate submission, replay and integrated failure.

## 9. Additional targeted regression cases

| Test | Required proof |
|---|---|
| T16 | Flight arrives next day, effective stay changes from four nights to three. Dated search uses derived dates; incompatible previous stay total never contributes to budget; allowed re-query or partial. |
| T17 | Three adults/two rooms, quote covers one room or unknown party scope: no full covered total, explicit uncertainty; exact-scope and valid unit-multiplier controls. |
| T18 | MCP child crash/timeout after one possible external attempt; full uncertain allowance retained, no further unauthorized sends, child terminated/reaped, unrelated valid results preserved, terminal event once. |
| T19 | Required key 422, duplicate same-key replay, conflicting body/stale version/concurrent different revision 409 before dispatch, guard released on terminal, cursor oldest-1 valid, older 410, future 422. |
| T20 | Advance clock through permitted source expiry; no expired display/reuse/replay/export or derived budget, distinct nonexportable-but-reusable facts retained only for approved purposes. No model transfer without permission. |
| T21 | Approved origin OPO and destination FCO with verified zone mapping resolve locally; unknown or ambiguous origin rejected/clarified before inference. Use fixtures until real catalog validated. |

## 10. Contract freeze checklist

Foundation owner implements canonical domain/REST/SSE schemas, representative demo fixtures and a test validating every shared record and cross-field invariant. Generate OpenAPI and TypeScript plus separate event schema/types in CI. Domain owners review examples, error semantics, candidate/price/retention assumptions and tool signatures before parallel work. Do not modify shared fields, statuses, paths, currency conventions or event names in domain PRs without explicit review. Gemini review and human design approval are complete. Finalize schema 1.0 only after executable contract checks, domain-owner review and the fixture foundation test; breaking changes require version update and migration decision. The old frozen Rome adapter, two-event callback and three-card shape are not production contracts.
