# Travel Planner — MVP Scope

| Document control | Value |
| --- | --- |
| Version | 1.0 — approved design baseline |
| Status | Accepted for offline foundation; live-provider, academic clarification and release gates remain pending (APPROVAL.md) |
| Date | 2026-12-12 (original v0.1 dated 2026-12-11) |
| Delivery deadline | 2027-01-14 |
| Team | Four students, including one Tech Lead |
| Additional monetary budget | EUR 0 |
| Language | English (application, code, documentation and presentation) |
| Related documents | PRD v0.1; Feasibility Studies 01–05 (conversation drafts) |

## 1. Purpose and release definition

The Travel Planner is a web application that produces personalized, actionable single-destination travel plans using a cooperative multi-agent system. A central LLM-powered coordinator delegates work to three LLM-powered specialists (flights, accommodation and sightseeing), collects grounded results, resolves dependencies and composes a validated travel plan.

The academic brief is the primary constraint: users provide a city and visiting time; specialized agents search actual sources of services; a single coordinator supports cooperation, task assignment, result collection and plan composition. MCP is preferred by the brief. The project makes actual MCP integration an accepted release requirement to demonstrate that capability explicitly. The product must not require additional paid subscriptions, APIs, hosting or dedicated GPU hardware.

The secondary objective is an engineering portfolio project: a coherent user experience, transparent agent execution, reproducible setup, typed contracts, automated tests and meaningful documented architecture decisions. It is not a booking platform.

### 1.1 Release tiers

| Tier | Definition |
| --- | --- |
| **Minimum academic release (Must)** | Every Must item and the mandatory release gates in section 11 pass. Real inference, real source retrieval, actual MCP calls and cross-agent cooperation are demonstrated; a fixture-only demo cannot replace this evidence. |
| **Target submission (Must + Should)** | All Must items plus as many Should items as capacity allows, especially the interactive map, usable export and a richer planning workspace. |
| **Stretch release (Could)** | Optional additions only after the minimum release is stable and the target submission is on track. |
| **Won't this release** | Explicitly excluded; not implied by the PRD or a technical study. |

A Must may not be silently downgraded because a provider is unavailable. The Tech Lead must approve a documented scope change; any change affecting the academic brief requires clarification with the professor. A product capability may degrade for an individual request without being removed from the release (see section 7).

### 1.2 Design principles

1. Ground travel facts in retrieved data; never invent bookable services, current prices, schedules, availability or source URLs.
2. Prefer deterministic code for arithmetic, filtering, validation and resource enforcement. Use LLMs for interpretation, tool selection and context-sensitive planning decisions.
3. Prefer a local-first, live-enhanced data strategy when the evidence supports it. Local real datasets, permitted caches and live external sources are complementary, not interchangeable.
4. Allow bounded cooperation and selective replanning; do not maximize agent autonomy for its own sake.
5. Keep the system a modular local application, with provider-independent domain contracts and as little infrastructure as practical.
6. Make uncertainty, source provenance and real execution events visible. Preserve useful partial results when possible.
7. Deliver the core before optional features. All technology choices in this document remain conditional on the technical spikes.

## 2. Target users and supported scope

**Primary persona:** an independent leisure traveler planning a short trip to one city, with optional budget and interests, who wants practical options and a coherent itinerary without registering an account.

**Secondary audiences:** the professor and reviewers assessing multi-agent behavior, and recruiters evaluating the public repository and reproducible demonstration.

### 2.1 Approved product boundaries

These limits are approved product scope controls, not additional requirements stated by the professor. See APPROVAL.md.

| Dimension | MVP boundary |
| --- | --- |
| Geography | One destination city worldwide, subject to source coverage; no promise of worldwide data completeness. Origin is required only for flights. |
| Duration | 2–14 calendar days inclusive (at least one night); acceptance scenarios focus on short trips of 2–7 days. Same-day and longer trips are deferred. |
| Dates | Today or future dates, in a valid order and supported by the selected providers. Destination-local dates are used for itinerary days. |
| Travelers | 1–4 adults, default 1; children, infants and complex group bookings deferred. Hotel room count is explicit or defaulted to 1 with occupancy uncertainty disclosed. |
| Flights | Round trip between the chosen origin and destination area, with nearby airports permitted when clearly identified. Connecting flights may be represented as supplied by a source, but multi-city/open-jaw search is excluded. |
| Accommodation | One property per plan, for the applicable stay dates. No split stays, booking or room inventory management. |
| Sightseeing | A day-by-day leisure itinerary, with grounded attraction candidates, approximate visit durations, and known opening hours when available. |
| Budget | Optional soft total-party budget; EUR as the default display currency. Other currencies are converted only using a known exchange rate or kept separate. |
| Interface | English-language web application, usable on a normal laptop browser; no login. Basic responsive layout; native mobile and production hosting are not required. |
| Distribution | Local execution; the Tech Lead selected a public development repository, subject to academic publication rules and source licences. A public hosted demo is optional. |
| Hardware | Normal CPU-based laptop; dedicated GPU must not be required. Internet may be needed for real inference, live data and map tiles. |

Initial verification destinations: Porto, Krakow, Rome, London and Tokyo. These are proposed test cases, not a geographical restriction or an assertion of provider coverage. SPIKE-01 established narrow Rome coverage only; expand validated coverage incrementally. Other destinations are not guaranteed; the mandatory demonstration will use at least one covered route and destination.

## 3. User journey and inputs

1. Enter a destination, start/end dates and traveler count. Supply an origin when requesting flights.
2. Select one or more primary planning components: Flights, Accommodation, Sightseeing. Optionally enter a budget and supported preferences.
3. Submit the request. The system validates it, creates an execution and reports actual agent/tool events while the work runs.
4. Inspect the resulting plan, candidates, cost breakdown, uncertainty, source links and warnings. Unselected components are visibly omitted, not silently priced at zero.
5. Request a supported change through the chat; only affected components are recomputed or searched as needed. The last valid plan remains accessible if the revision fails.
6. Optionally open the map, compare available alternatives and export the plan when these target-submission features are implemented.

### 3.1 Input contract (semantic, not an API schema)

| Field | Required? | Behavior |
| --- | --- | --- |
| Destination city | Yes | Resolve to an unambiguous city/country; ask the user to select when ambiguous. |
| Start and end dates | Yes | Validate range and supported duration before calling any model/provider. |
| Origin city or airport | Conditional | Required for flights; ignored or omitted otherwise. |
| Travelers | Default 1 | Positive integer within the supported range. |
| Selected components | Yes | At least one of Flights, Accommodation, Sightseeing. |
| Total budget | No | Positive amount with currency, interpreted as a soft limit for the entire party. |
| Interests | No | E.g. culture, history, food, nature; constrain attraction ranking when applicable. |
| Accommodation preference | No | E.g. budget, standard, comfort, location; applied when accommodation is selected. |
| Travel pace | No | E.g. relaxed, balanced, busy; default balanced. |
| Rooms | Conditional/defaulted | Applicable to accommodation; explicit or defaulted, subject to source coverage. |
| Additional preferences | No | Optional bounded free text; unsupported constraints are disclosed, not silently ignored. |

The map, budget panel and export are derived capabilities, not independent specialist agents. Users may choose which available panels to show; export is an on-demand action. Internal cost validation still runs when a budget is supplied, even if the budget panel is hidden. Essential uncertainty and overspend warnings must remain visible.

## 4. MoSCoW scope register

**Must:** mandatory for the minimum release. **Should:** high-value target features; their absence does not invalidate the academic release. **Could:** stretch features. **Won't:** explicitly out of scope. The register supersedes earlier provisional P0/P1/P2 labels for release planning. PRD references refer to the v0.1 draft; NFR references are expanded in section 8.

### 4.1 Must have

| ID | Capability | Minimum scope / acceptance summary | PRD trace |
| --- | --- | --- | --- |
| M01 | Request form and validation | City, dates, party size, component selection, conditional origin and optional preferences. Invalid input is rejected without inference. | FR-01, FR-02, FR-03 |
| M02 | Anonymous web workspace | English form, run status, structured results and warnings; no account. A completed plan remains usable for a supported revision in the active session. | FR-10, FR-12 |
| M03 | Central coordinator | A real LLM participates in task planning, assignment, result aggregation and composition; deterministic runtime enforces permissible actions. | FR-04 |
| M04 | Flight specialist | Uses an LLM and retrieves actual source information for the requested route/date where available; returns grounded options or an explicit degraded/unavailable result. | FR-05, FR-16 |
| M05 | Accommodation specialist | Uses an LLM and searches real properties or provider offers; dates, location and occupancy/price status are explicit. | FR-06, FR-16 |
| M06 | Sightseeing specialist | Uses an LLM and searches real attractions; creates a personalized daily itinerary using grounded candidate references. | FR-07, FR-16 |
| M07 | Real data tools and MCP | Actual retrieval from real sources in each specialist domain; at least one real MCP client-to-server tool invocation in the end-to-end live demonstration. No fictitious MCP claims. | FR-04–07, FR-16; brief |
| M08 | Cooperative planning | At least one observable cross-agent dependency and one selective replanning scenario; bounded execution, independent tasks concurrent when safe. | FR-08 |
| M09 | Deterministic validation and budget | Validate references, dates, known scheduling conflicts, costs and budget status; show deviations and incomplete coverage. | FR-09, FR-10, FR-16 |
| M10 | Bounded conversational revision | The first required natural-language edit is different sightseeing interests; cheaper accommodation is optional. Preserve unaffected valid components; no unrestricted chatbot. | FR-12 |
| M11 | Source provenance | Show source and retrieval/freshness information where available; distinguish actual facts, cached/static observations, estimates, unknowns and fixtures. | FR-16 |
| M12 | Real execution visibility | Show selected agents' actual states, tool actions, validation/replanning events, failures and completion; no fake progress percentages. | FR-15 |
| M13 | Graceful degradation | Quota, timeout, empty results, invalid output and provider failure handling; preserve valid partial results and stop safely. | FR-17 |
| M14 | Zero-cost enforcement | Free-only provider/model allowlist, no automatic paid fallback or billing, shared execution limits and safe failure. | NFR-01, NFR-02 |
| M15 | Deterministic tests and labelled demo mode | Offline fixture/model tests without paid or external inference/data calls; visible demo designation and separation from real planning. | NFR-06, NFR-09 |
| M16 | Reproducible local delivery | Locked dependencies, documented launch, basic CI, README, architecture/decision records, English presentation and real demonstration evidence. | NFR-04–09, NFR-11–12 |
| M17 | Basic application security | Backend-only credentials, scoped tools, validation, session isolation, safe logs and approved data use. | NFR-08 |

### 4.2 Should have — target submission

| ID | Capability | Scope / acceptance summary | PRD trace |
| --- | --- | --- | --- |
| S01 | Interactive map | Display real coordinates for selected accommodation and attractions; day filter or selection, clear source attribution, graceful tile failure. | FR-13 |
| S02 | Portable export | Download a JSON snapshot of the validated plan and/or print a readable PDF; preferred target is both. No additional inference; preserve sources and warnings, subject to data rights. | FR-14 |
| S03 | Expanded chat controls | Support both core edit types, alternative selection and simple preference/budget changes; invalidate only affected components. | FR-12 |
| S04 | Richer plan presentation | Separate flight/stay/itinerary panels, expandable candidate details and source links; user controls visibility of derived panels. | FR-03, FR-10, NFR-10 |
| S05 | Local catalog import | Reproducible import from licensed public datasets for cities, airports, hotels and attractions, with version/provenance manifests. A small subset is sufficient; a massive catalog is not required. | FR-05–07, FR-16, NFR-09 |
| S06 | Secondary inference provider | One independently validated, free and terms-compliant fallback, configured through the same agent-facing interface. | FR-17, NFR-01–02 |
| S07 | Session recovery | Retain validated plan and permitted candidate data across page refresh and, if practical, backend restart; no accounts or cross-device sync. | FR-12, NFR-09 |
| S08 | Useful progress controls | Cancellation, elapsed time, token/tool counters where reported and reconnect/recovery without repeating the planning run. | FR-15, FR-17, NFR-07 |
| S09 | Containerized launch and browser smoke tests | Document a one-command local demo, ideally using Docker; verify core browser journey and error handling. | NFR-06, NFR-09 |
| S10 | Expanded evaluation and portfolio material | Repeatable live LLM evals, measured results, screenshots and short demonstration video; no fabricated benchmark claims. | NFR-06–07, deliverables |

### 4.3 Could have — stretch goals

| ID | Capability | Scope / acceptance summary | PRD trace |
| --- | --- | --- | --- |
| C01 | Multiple full-plan variants | Budget, balanced and comfort variants only when distinct grounded, compatible combinations exist. Reuse retrieved candidates; do not run the whole workflow three times. No forced three-way comparison. | FR-11 |
| C02 | Calibrated estimation engine | Evidence-based flight/accommodation price ranges and deterministic preflight budget estimates, only with lawful, representative calibration data. | FR-09, FR-16 |
| C03 | Additional providers and expanded coverage | Additional real data sources, larger catalogs, improved freshness or broader validated destination coverage. | FR-05–07, FR-17 |
| C04 | Advanced revisions | Change dates/destination with explicit full invalidation or regeneration; undo/history UI and richer conversational requests. | FR-12 |
| C05 | Enhanced map and export | Actual pedestrian routing where a free compliant service is validated, calendar export, or dedicated server-generated PDF. | FR-13–14 |
| C06 | Local CPU LLM fallback | Optional local inference only if hardware, speed and tool-calling tests pass. No GPU requirement. | FR-17, NFR-11 |
| C07 | Public hosted demo | Free, compliant hosting with abuse protection and acceptable quotas; not needed to graduate or publish the repository. | Deliverables |
| C08 | Advanced engineering extras | OpenTelemetry dashboards, broader browser/platform tests, release automation and advanced evaluation reports. | NFR-06–07, NFR-09 |

### 4.4 Won't have in this release

| ID | Capability | Reason |
| --- | --- | --- |
| W01 | Authentication, profiles, social features, cross-device sync | Not needed for anonymous travel planning. |
| W02 | Direct flight/hotel booking, payments, reservations or transaction processing | Explicit product exclusion; only external source/service links. |
| W03 | Multi-city trips, open-jaw trips, split hotel stays, complex groups | Introduces substantially different constraints and data needs. |
| W04 | Guaranteed live prices, guaranteed availability or guaranteed complete worldwide coverage | The project cannot make guarantees it cannot verify. |
| W05 | Paid APIs, paid model fallback, mandatory paid hosting or dedicated GPU | Violates the zero-additional-cost constraint. |
| W06 | Native mobile apps, production-scale multi-tenant infrastructure | Outside academic and portfolio scope. |
| W07 | Distributed microservices, Kubernetes, external job broker, vector DB or agent-to-agent network without demonstrated need | Infrastructure complexity is not a project goal. |
| W08 | Unbounded agent loops, open-ended agent debate or unrestricted tool/SQL/shell execution | Unnecessary, costly and unsafe. |
| W09 | Production synthetic flight/hotel offers presented as real; automated bulk scraping without rights | Conflicts with the brief, data integrity and source terms. |
| W10 | Advanced ML pricing prediction, model training/fine-tuning, full transport routing | Insufficient benefit for the deadline; evidence-based simple estimates remain possible under C02. |

If capacity falls short, remove Could items first, then defer Should items. Do not trade away grounded data, real cooperation, zero cost or core correctness for visual polish.

## 5. User stories and acceptance criteria

The following scenarios are the executable-behavior baseline. Fixtures may supply deterministic inputs for tests, but real-run gates require actual models and sources. Acceptance criteria are independent of framework, transport and database choices.

| Story | User story | Acceptance criteria (Given / When / Then) | Scope |
| --- | --- | --- | --- |
| US01 | As a traveler, I want to enter and validate my trip. | Given valid city, dates and selected components, when I submit, then a single run is created. Given invalid dates, missing required origin or ambiguous destination, then the UI requests correction without calling LLMs or travel providers. A user can submit with no budget or optional preferences. | M01–02 |
| US02 | As a traveler, I want to choose only the services I need. | Given Sightseeing only, when planning runs, then neither Flight nor Accommodation agent or their search tools are called; the result shows only requested content and applicable cost information. Repeat for other supported selections. | M01, M03, M09 |
| US03 | As a traveler, I want relevant flight options. | Given a valid round-trip request and an accessible source, when the Flight Agent runs, then it invokes a real data tool and returns grounded route/date candidates with source, schedule and price status. If no eligible live offer is available, show verified indicative information or an explicit unavailable status; never generate a flight number or time. | M04, M07, M11, M13 |
| US04 | As a traveler, I want accommodation matching my preferences. | Given stay dates, destination and party size, when the Accommodation Agent runs, then grounded properties or offers are returned with location, relevant characteristics, source and occupancy/price uncertainty. If a preference cannot be assessed, it is disclosed rather than claimed satisfied. | M05, M07, M11 |
| US05 | As a traveler, I want an itinerary suited to my interests. | Given real attraction candidates and preferences, when the Sightseeing Agent plans, then visits reference existing candidates, are organized by destination-local day, respect known opening times and feasible time windows, and state unknown hours or approximations. The plan does not schedule a confirmed conflicting visit. | M06, M09, M11 |
| US06 | As a traveler, I want the components to work together. | Given a real or controlled late-arrival scenario, when the coordinator receives flight information, then the sightseeing plan is adjusted or restricted by the new arrival window. The trace identifies the dependency and affected component. Given existing feasible alternatives, then new searches are not required solely to demonstrate cooperation. | M03, M08, M12 |
| US07 | As a traveler, I want transparent costs. | Given comparable costs, when the plan is validated, then total party costs are calculated without a model, and a known overrun is displayed with its amount. Given estimated ranges, unknown costs or unsupported currencies, then the subtotal/interval and incomplete budget status are disclosed. Unknown is never counted as zero. | M09, M11 |
| US08 | As a traveler, I want to change my trip conversationally. | Given a valid plan and a supported natural-language request (cheaper stay or changed interests), when the coordinator interprets it, then only affected selections are updated or searched; unaffected candidate IDs remain stable. If the edit fails, the last valid plan remains available. Unsupported changes receive a clear response, not a fabricated success. | M10, S03, C04 |
| US09 | As a traveler, I want to know what the AI is doing. | Given an active run, when agents and tools actually start, finish, fail or trigger validation/replanning, then matching readable events appear in the UI. Demo executions and simulated model responses are visibly labelled. | M12, S08 |
| US10 | As a traveler, I want useful results even when a service fails. | Given a timeout or quota failure in one agent, when other agents succeed, then their valid results are retained; the failed component states unavailable/partial with a reason. No paid fallback or repeated runaway execution occurs. | M13–14, S06 |
| US11 | As a traveler, I want to see places on a map. | Given a validated plan with coordinates, when I open the map, then the corresponding hotel/attractions appear, missing coordinates are reported, and a tile failure does not invalidate the itinerary. Approximate straight lines are not described as navigation routes. | S01 |
| US12 | As a traveler, I want a portable copy of my trip. | Given a completed or partial plan, when I export, then a permitted JSON snapshot and/or print-ready document contains selected components, provenance, uncertainty and cost coverage, with no secrets and no model call. Restricted provider data is omitted or handled according to its terms. | S02 |
| US13 | As a traveler, I want to compare options. | Given sufficient distinct compatible candidates, when I request alternatives, then the system produces feasible variants from existing results, with differences and comparable cost coverage. If insufficient, show fewer or no alternatives and explain why. | C01 |
| US14 | As a reviewer, I want to run the project and see its engineering evidence. | Given a clean supported environment, when I follow the documented setup, then I can run the labelled demo without API keys, execute deterministic tests, and configure real mode with legitimately available free credentials. Evidence distinguishes live inference/source runs from fixtures. | M15–17, S09–10 |
| US15 | As a traveler, I want my trip isolated from other sessions. | Given two different sessions, when one requests or revises a plan, then it cannot read or alter the other's plan; invalid session/run identifiers do not expose data. | M02, M17, S07 |

## 6. Business rules and planning behavior

### BR-01 — Component dependencies

Only requested specialists run. The coordinator and validators may run for any valid request. If flights are not requested or grounded times are missing, do not assume arrival/departure times. Use user-provided times if available; otherwise make arrival/departure-day plans flexible and mark timing unverified. If accommodation is not requested or unavailable, use a clearly labelled city-center/reference point for geographical grouping, not a fictional hotel. A missing component is not a reason to run an unrequested agent.

### BR-02 — Coordinator and genuine cooperation

- The coordinator receives the normalized request and produces an actionable, structured task plan; code validates this plan against selected components and allowed actions.
- Specialists use real LLM inference in normal planning and search their actual data tools. They return structured results (candidates, status, references and warnings), not only free text.
- Independent discovery may run concurrently under shared quotas; dependent scheduling waits for needed results or uses explicit missing-data assumptions.
- The coordinator uses specialist results to make plan decisions and compose the final output. At least one meaningful dependency (e.g. flight arrival constrains itinerary) must be visible in the resulting plan and execution events.
- A deterministic validator checks results before and after composition. Valid candidate IDs and their source fields are retained; LLM-generated text cannot overwrite source facts. Invalid hard constraints prevent the affected selection from being represented as a valid plan.
- If a conflict can be corrected using existing candidates or a deterministic operation, do that first. If more agent work is likely to help and resources allow, the coordinator may request a selective replan. No arbitrary agent-to-agent chat or indefinite cycles.

### BR-03 — Revisions and dependencies

A revision creates an updated plan only after validation; do not destroy the last valid plan on failure. Serialize or reject conflicting updates to the same plan. A change to the hotel may affect stay cost and itinerary geography; changed interests affect sightseeing and relevant costs; changed flight times affect arrival/departure windows and possibly accommodation dates. The MVP supports at least one edit type; expanded changes are optional per S03/C04. Keep original source facts and unaffected selections stable when still valid. Recalculate costs deterministically after a revision. Ask for clarification when intent is ambiguous.

### BR-04 — Dates, time and occupancy

Use source time zones/offsets for flight events and destination-local time for itinerary days. Hotel nights are calculated from the selected check-in/check-out dates, not simply the number of itinerary days; overnight flights can change those dates. Include reasonable transfer/check-in and departure buffers where supported and identify assumptions. Never infer confirmed hotel capacity or opening hours from absent data. Do not schedule known overlapping activities or visits outside known applicable opening hours. Use approximate visit durations or broad time blocks when precision is not supported. No claim of exact travel times without an actual routing source.

### BR-05 — Money and budget accounting

- The user budget is optional and a **soft** limit for all travelers together. It may be exceeded, but never silently.
- Normalize pricing units (per person, per room/night, per stay, total party) with traveler/room/night multipliers only where valid. Do not multiply a price already quoted as a total. Use precise decimal or minor-unit arithmetic and defined rounding rules.
- Record currency, pricing basis, covered components and known inclusions/exclusions. Taxes, baggage, transfers, meals and fees are not assumed included unless supported. Present excluded or unknown expenses visibly; do not call a selected-component subtotal a guaranteed full trip cost.
- Only combine currencies with an identified, dated conversion rate. Otherwise report separate totals and an indeterminate budget comparison for the combined plan.
- For grounded estimates, show a range or clearly labelled indicative amount and the basis. An arbitrary heuristic or model guess is not an acceptable production price. If no defensible estimate exists, return unknown.

| Budget outcome | Rule |
| --- | --- |
| Known/comparable total at or below limit | Show the covered total and remaining margin. Stop budget optimization unless the user requests it or another issue requires work. |
| Known/comparable total above limit | Show overrun amount; rank existing eligible alternatives before considering another search. If none improves the plan or limits prevent further work, return the best available valid option with warning. |
| Complete estimated interval | If the entire interval is below/above the limit, report that for the estimate only; if it crosses the limit, show uncertainty. Never label the estimate a guarantee. |
| Missing costs, unsupported currency or incomplete coverage | Show known subtotal and missing elements. Budget status is indeterminate unless the comparable known lower amount alone already exceeds the budget, in which case disclose the minimum known overrun. |
| No budget supplied | Show available cost information without generating a budget-fit claim. |

**Early feasibility and token conservation:** before expensive calls, use only available, comparable, eligible prices or a defensible estimate to check the budget. A minimum over current candidates is not a global market lower bound. If a known lower amount exceeds budget and no authorized, worthwhile alternative remains, stop automatic budget optimization and return available valid results with warning; do not keep asking the coordinator to reconsider the same candidates. This does not justify skipping unrelated requested components merely because the budget is soft. A final composition/validation call may still be necessary. Never use speculative estimates to declare a trip impossible.

### BR-06 — Data integrity, provenance and estimation

| State | Meaning / presentation |
| --- | --- |
| LIVE | Retrieved from a source during this execution; not equivalent to a guaranteed bookable offer. |
| CACHED | Previously retrieved observation; include freshness and avoid claiming current availability. |
| STATIC | Real catalog/dataset information; useful for geography and real entities, not proof of present schedules, prices or inventory. |
| ESTIMATED | Supported indicative amount/range or planning assumption, with methodology or source and limits. |
| SYNTHETIC | Fixture or replayed simulated data in labelled demo/test contexts only; never represented as current real results. |
| UNKNOWN | Not available or not verifiable; explicitly represented, not inferred. |

Provenance is field-level where facts differ in origin or status. Store source identifier/URL, retrieval time, observation time or dataset version when known, availability status, and applicable licence/storage restrictions. Distinguish a search executed now from the observation's age. A real property with an unknown price remains a useful real property. Historical route data must not be presented as a currently operated flight. Generated summaries must not alter source price, time or URL fields. Use official/primary links where available; no fabricated booking links.

### BR-07 — Resource limits (provisional starting configuration)

These are approved initial project-controlled caps, not verified provider quotas. Exact safe stage reservations and feasibility of the 90-second deadline remain subject to F03 and separately approved live evidence. Changes require documented reasoning and human approval. No configuration may permit paid consumption.

| Control | Proposed initial limit |
| --- | --- |
| LLM calls, full planning run | Target 5 without replan, using deterministic discovery; hard cap 12 including any recovery attempts. |
| LLM calls, supported revision | Hard cap 6, including retries/fallback; use a new full run for a full regeneration. |
| Data/tool calls, full run / revision | Hard cap 12 / 6, counted across all agents including failed attempts. Enforce lower per-provider quotas as needed. |
| Automatic replan cycles | At most 1 per run/revision (may affect several authorized agents within remaining resources). |
| Concurrent model requests | One in-flight model request initially; up to two only after validation and subject to verified rate/token availability. One live run at a time. |
| Retry | Zero automatic retries in initial product live evaluations. Any later bounded recovery requires explicit approval and counts within global caps; no retry on invalid credentials or exhausted quota. |
| External request timeout | Initial target 15 seconds per attempt; validate against provider behavior. |
| Global execution deadline | Initial hard deadline 90 seconds; normal complete-trip latency target around 30 seconds, not a release SLA. |
| Tokens | Explicit stage-specific upper bounds for serialized requests and generation; shared run/provider reservations and durable non-secret accounting. Establish safe bounds in F03; never use observed mean as a cap. |
| Monetary exposure | EUR 0; free-only approved accounts, models and tools; no automatic paid routing. |

Reserve shared resources atomically before concurrent dispatch. Count actual provider attempts (including automatic SDK retries); disable or bound hidden retries. Track reported token usage and conservative reservations where exact usage is unavailable. Respect provider-specific windows, quota exhaustion and retry guidance; do not evade quotas via artificial account/key rotation. Reserve enough resources for final validation/composition where practical. On exhaustion, return existing validated information without a further model call if necessary. A local timeout/cancellation may not reverse external consumption already incurred.

## 7. Fallback and failure contract

Real planning is the default when configured. Each requested component returns a status such as SUCCESS, PARTIAL, NO_MATCH, UNAVAILABLE or NOT_REQUESTED. A run can complete fully, complete with warnings/partial results, fail, time out or be cancelled. A failed search is not proof that no service exists.

| Condition | Required behavior |
| --- | --- |
| Invalid/ambiguous input | Reject or clarify before calling agents. |
| Flight live prices or availability unavailable | If permitted, use real indicative observations/verified route information with age and explicit limitations; otherwise mark pricing or component unavailable. Do not invent dated flight schedules or imply booking availability. |
| Hotel live rates unavailable | Return real catalog properties with unknown price/occupancy or a justified estimate. Do not imply dates are available. |
| Attraction hours unavailable | Return grounded attraction with flexible suggested slot, indicate hours unverified; avoid known conflicts. |
| External quota exhausted, rate limit or outage | Use authorized local data/permitted cache or approved free fallback when available. No repeated requests after a hard quota is exhausted. |
| LLM timeout / transient provider failure | One bounded recovery action if permitted; retain tool results rather than rerunning successful searches. If no working model remains, report AI limitation and show only independently validated results. |
| Invalid tool arguments / model output | Reject or allow a bounded correction; never silently accept an invented ID or unverifiable source field. |
| Cross-agent conflict | Resolve deterministically where possible or selectively replan once. If unresolved, mark/drop affected invalid selections and return valid partial information with a warning. |
| Budget cannot be met | Return best known valid option with overspend/uncertainty notice; no endless re-optimization. |
| All requested sources unavailable | Explicit unavailable/failed result; do not silently substitute synthetic offers. |
| Browser disconnect / repeated submission | Do not automatically start another planning run; use an operation identifier or equivalent idempotency mechanism for retries of the same accepted submission. Expose run status or a clear interrupted state. Reconnect/cancel controls are target features under S08. |
| Demo mode | Explicitly selected or clearly designated at startup. Fixtures and simulated models are labelled; actual demo runtime events are real events about simulated inputs, not evidence of live service calls. |
| Source terms prohibit persistence/export | Keep results only for the allowed lifetime/use; redact or omit restricted material in exports and repo fixtures. |

**Academic fallback boundary:** a labelled fixture demonstration is useful for reliability but is not a replacement for proving real LLM use and real source retrieval in the project. If live flight offers are unattainable, the team must validate a legitimate real flight-related source and confirm with the professor that clearly indicative data is acceptable. If no real source can be demonstrated in a specialist domain, the academic gate remains unresolved rather than being marked complete.

## 8. Non-functional requirements and engineering constraints

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| NFR-01 | Zero additional monetary cost | Account settings and documented free eligibility; approved provider/model/tool list; tests reject paid/unknown configurations. No credit-card trial or subscription upgrade required for the core. |
| NFR-02 | Resource efficiency | Shared resource counters, bounded retries/replanning, candidate filtering before inference, selective component execution and no model calls for arithmetic/map/export. |
| NFR-03 | Reliability | Validate typed results and all selected references; report partial/unavailable outcomes; test malformed output, timeouts, missing prices and conflicts. |
| NFR-04 | Modularity | Specialist modules depend on shared contracts and provider interfaces; no direct cross-agent mutation or framework-specific objects in public domain contracts. |
| NFR-05 | Maintainability | Consistent English naming/documentation, lockfiles, focused PRs and accepted ADRs for major decisions. |
| NFR-06 | Testability | Automated unit, contract and integration tests with fixtures; repeatable full-flow test; live evals executed separately and explicitly. |
| NFR-07 | Observability | Run/agent/tool IDs and timestamps; meaningful event sequence, duration and usage where reported; no simulated activity presented as live. |
| NFR-08 | Security and privacy | Secrets kept server-side and out of Git/logs/exports; scoped read-only tools, parameter validation, safe external content handling, session isolation and local-only network exposure by default. |
| NFR-09 | Reproducibility | Documented CPU-friendly setup, pinned tool/runtime versions and lockfiles, seed/demo fixtures, reproducible tests and approved source manifests. |
| NFR-10 | Usability | Structured results, explicit missing-data states, understandable warnings, accessible labels and keyboard-operable primary controls. |
| NFR-11 | Hardware independence | Core and demo run on a normal CPU laptop without dedicated GPU or paid infrastructure. |
| NFR-12 | English language | All user-facing content, code, documentation, tests and presentation in English. |

### 8.1 Security and data handling minimums

- Use a backend-held configuration with an ignored local secret file or equivalent. Do not send API keys to browsers or LLM contexts.
- Tool permissions are scoped by agent and request. No unrestricted shell, database, network or filesystem tools. Use parameterized queries and validated arguments; treat search content as untrusted data, not instructions.
- Reject untrusted instructions embedded in tool results by enforcing tool allowlists, validation and source-field ownership outside the LLM. Prompt text alone is insufficient protection.
- Protect session IDs, enforce ownership on plan/run access, avoid exposing internal exceptions, and render external text safely. For cookie-based sessions, configure appropriate cookie, origin and CSRF protections. A public deployment needs a separate security review and abuse controls.
- Restrict storage, sharing and export according to provider and dataset terms. Default to no persistent storage of dynamic third-party offers unless permitted. Keep public fixtures free of restricted or sensitive data. Use source manifests and third-party notices for redistributable datasets.
- Keep logs minimal and operational: no credentials, hidden model reasoning, unrestricted tool payloads or unnecessary personal data. User-facing events are separate from internal diagnostic logs.

## 9. Historical technology candidates and remaining validation

The following table preserves the original technology candidates. The selected design is in ARCHITECTURE.md and ADRS.md; historical studies are not approval of live providers, account quotas or exact product dependency versions. The team must verify actual account access, current terms/licences and measured compatibility before selecting them. Do not equate paid chat subscriptions with API credits. Do not rely on a time-limited trial expiring before delivery.

| Area | Leading candidates | Decision condition |
| --- | --- | --- |
| Flight and hotel data | SerpApi; Aviasales indicative data; legitimate free alternatives; licensed real catalog sources | Real authenticated examples, date/route coverage, quota and storage/export terms; confirm indicative fallback with professor. |
| Geography and attractions | GeoNames, OurAirports, Overture Places, Wikidata, OSM | Representative sample import, relevant fields, source licences, attribution and local query quality. |
| Web research | Tavily / Tavily MCP or a validated alternative | Free access, actual retrieval, invocation compatibility, terms and resource limits. |
| LLM inference | Groq, Cloudflare Workers AI; OpenRouter as alternative; other free providers if eligible | Account-specific quotas, zero monetary exposure, tool calling, output validity, data handling and regional terms. Gemini API remains conditional on its applicable terms; local CPU inference is optional. |
| Agent framework and orchestration | PydanticAI + asyncio vs. LangChain + LangGraph | Same small scenario, same model and tools; compare reliability, complexity, observability and test effort. No need for two production frameworks. |
| MCP | Official Python SDK or FastMCP; one modular server proposed; Tavily MCP as complementary source | Real client/server invocation, compatible versions, tool schemas, lifecycle and testability. |
| Application | FastAPI; React/TypeScript/Vite (Vue alternative); lightweight Python UI if necessary | Vertical slice with typed responses, readable UI, actual events and team skills. |
| Storage and data import | SQLite, DuckDB/Python import; PostgreSQL only if justified | Small real dataset, indexed lookup, state lifecycle, licence separation and concurrency. |
| Events and maps | REST + SSE; Leaflet or MapLibre | Actual event delivery, failure behavior, provider attribution and no hidden fees. |
| Engineering workflow | uv/npm, Ruff/mypy, ESLint, pytest, Vitest/Playwright, GitHub Actions; Docker optional for target | Locked install and no-key CI; supported developer OS and reproducible demo. |

The scope deliberately does not require a separate gateway service, microservices, message broker, vector database, production observability platform or full-scale ETL. A small shared adapter/policy or framework-provided capability is sufficient if it satisfies the acceptance criteria.

## 10. Historical consolidated technical spikes

These replace the separate long PoC lists from Feasibility Studies 01–05. Spikes are disposable or narrowly reusable experiments, not authorization to build the product. Record pass/fail, evidence and decision; timebox work and stop evaluating alternatives when the uncertainty is resolved. No secrets in output, screenshots, commits or shared research prompts.

| ID | Scope and evidence required | Owner proposal | Stop / fallback decision |
| --- | --- | --- | --- |
| SPIKE-01 | Real flight and accommodation searches for at least one future route/stay, real attraction results, one small licensed catalog import, observed quotas and applicable terms. Record which fields are actually available. | Domain owners; Tech Lead coordinates | Select the smallest usable set of sources. If no eligible live fares/rates exist, verify indicative/real-catalog fallback; seek professor approval if academic interpretation is uncertain. |
| SPIKE-02 | Compare at most two eligible free inference candidates first, using the same compact prompts/tools/fixtures. Verify actual tool execution, typed output, usage, latency and quota limits. | Tech Lead | Choose the first candidate meeting hard gates and a tested secondary if feasible. Extend shortlist only if both fail. |
| SPIKE-03 | Small coordinator + flight + sightseeing scenario with real MCP invocation, a late-arrival dependency, bounded selective revision, failure isolation and real events. Compare final orchestration candidates only where uncertainty remains. | Tech Lead | Choose the simplest approach that passes the behavior and compatibility tests. Avoid implementing two complete frameworks. |
| SPIKE-04 | One vertical slice: validated request, structured response, real execution events, small local catalog and basic UI. Validate state isolation and a map marker only if the latter affects stack choice. | Tech Lead + one domain owner | Keep the simplest frontend/backend setup delivering the essential workspace. Defer advanced UI and recovery. |
| SPIKE-05 | Clean install with locked dependencies, no-key test run and documented local launch; optionally container smoke test. | Tech Lead + teammate | Keep one proven launch path and one package manager per ecosystem; add Docker after core if necessary. |

### 10.1 Spike decision gates

1. No paid dependency, required billing activation, quota-evasion mechanism or unapproved data use.
2. At least one real source in each specialist domain and one viable free model capable of the required tool/structured-output workflow.
3. A working actual MCP client-to-server call and at least one bounded cross-agent dependency.
4. A supported local installation path, coherent shared data contracts and testable failure behavior.
5. A written ADR or decision note for each selected option, including rejected options, evidence and remaining risk.

If a critical spike fails, resolve that specific risk before spending time on optional features. Do not treat a documentation table as a successful test. A failed alternative is useful evidence and does not by itself block the release if another compliant implementation passes.

## 11. Verification, success metrics and release gates

### 11.1 Mandatory release gates (pass/fail)

| Gate | Objective evidence |
| --- | --- |
| G01 — Functional coverage | Every M01–M17 item is implemented and its associated acceptance checks pass, or an explicitly approved scope change is recorded before release. |
| G02 — Real multi-agent system | At least one recorded end-to-end real planning run for a covered origin/destination uses the coordinator and all three specialists with real inference, real source retrieval in each domain, and an actual MCP call. The final plan includes usable grounded results in all three domains; indicative flight information is acceptable only if academically confirmed when live offers are unavailable. |
| G03 — Cooperation | Show one cross-agent temporal/geographical dependency and one selective replanning/revision scenario with before/after state and actual runtime events. Unaffected valid candidate IDs are preserved and no unnecessary search is made in the reuse scenario. |
| G04 — Correctness and integrity | All hard validation assertions pass on the release suite: no accepted fabricated candidate IDs, prices, URLs or schedules; no known hard scheduling conflict presented as valid; no invalid budget arithmetic or unknown-as-zero. |
| G05 — Resilience and limits | Deterministic failure cases demonstrate timeout/quota behavior, partial results, bounded attempts and safe termination. No paid fallback, no uncontrolled recursion and no duplicated run due to retried submissions or event reconnection where supported. |
| G06 — Zero additional cost | Document eligible free-only configuration and current account restrictions. CI and demo tests require no external inference or travel API credentials. Real runs use only approved free accounts/services. |
| G07 — Quality and reproducibility | CI is green on the release commit; fresh setup and labelled demo launch are independently reproduced by at least one teammate. Secrets are absent from committed files and generated artifacts; dependency/licence concerns are reviewed. |
| G08 — Delivery | README, MVP/architecture documentation, accepted ADRs, test/eval evidence and English academic presentation are ready. Each member can explain their contribution. Repository is publishable subject to course rules. |

A live-provider outage on presentation day may justify using the labelled demo mode plus previously captured legitimate live evidence. That is a presentation contingency, not a way to pass G02 without a real run having succeeded before the release.

### 11.2 Minimum deterministic coverage

Maintain a small named fixture suite. At least the following scenarios must pass in ordinary CI without real LLM or travel-data requests:

| Case | Expected outcome |
| --- | --- |
| T01 — Complete trip | All selected specialists execute; a typed and grounded plan is composed. |
| T02 — Sightseeing only | Unselected agents/tools are not called. |
| T03 — Invalid dates or missing origin | Request rejected before inference. |
| T04 — Late arrival / departure | No known timing conflict in the accepted itinerary. |
| T05 — Budget exceeded with cheaper existing candidate | Reuse existing candidate; deterministic totals and selective adjustment. |
| T06 — Budget cannot be improved | Return overrun warning; stop within limits. |
| T07 — Unknown price / mixed currencies | Report subtotal or separate currencies; no invented total. |
| T08 — Unsupported or fabricated model reference | Reject invalid candidate and preserve source facts. |
| T09 — One provider times out or reaches quota | Preserve unrelated validated results; explicit degraded status. |
| T10 — All inference providers unavailable | Stop safely; no paid or silently synthetic substitute. |
| T11 — Concurrent resource limits | Atomic reservation prevents excess attempts; retry/fallback counted. |
| T12 — Chat revision succeeds/fails | Preserve unaffected valid components and prior plan on failure. |
| T13 — Untrusted tool content | Cannot expand permissions, leak credentials or overwrite validated facts. |
| T14 — Session isolation and duplicated request | Different sessions cannot read/modify each other's data; no duplicate run for the same accepted operation or event reconnection (where reconnect is supported). |
| T15 — Demo and provenance | Explicit mode/data labels; real operational events distinguish simulated inputs. |

Add frontend tests for the core form, result uncertainty and execution status. Add browser smoke, map, export and recovery tests as the associated Should features are implemented. The deterministic full-flow test must exercise actual application orchestration, not simply return a prebuilt final response.

### 11.3 Live model evaluation and performance targets

The following are proposed engineering targets, not verified benchmarks or promised SLAs. Record actual sample size, model/provider ID, relevant configuration, outcome, call count, reported tokens and latency. A small sample is evidence of behavior, not a statistical guarantee.

| Metric | Initial target / interpretation |
| --- | --- |
| Structured output validity on first attempt | >= 95%; evaluate on the selected model with at least 20 small representative output tasks if quotas allow. |
| Correct tool selection/arguments | >= 90%; use the same fixed scenarios for model comparison. |
| User preference/constraint satisfaction | >= 95% of objectively assessable checks; hard constraints still require 100% acceptance-time enforcement. |
| Fabricated source facts / invalid IDs accepted | 0 in all evaluated accepted results (release gate). |
| Resource-limit violations | 0 (release gate). |
| Standard full-trip inference | Aim for 5 calls without replan; never exceed the configured cap. The target is not yet demonstrated in the product. |
| End-to-end latency | Aim for <= 30 seconds in a normal covered run; enforce the configured global deadline, record elapsed time and report failures. No guarantee under external outages. |
| Additional monetary cost | EUR 0 (release gate). |

Start with compact tasks and a small set of real full-flow scenarios (normal, late arrival, selective edit, missing data where feasible). Expand toward the earlier proposed 20-scenario evaluation dataset only within free quotas. If a target is missed, report the measured result and mitigation rather than changing the denominator or inventing a passing result. Automated deterministic validation is mandatory even if a model benchmark looks good. Subjective itinerary quality can be reviewed by the team; no paid LLM judge is required.

### 11.4 Evidence to retain

- Sanitized real-run event trace, provider/model identifiers and allowed source references (no raw restricted offers or credentials).
- Before/after cooperation or revision example, showing preserved IDs and recalculated costs.
- CI results, deterministic test report and separate live evaluation summary with failures included.
- Setup instructions, source manifests/attributions, supported modes and known limitations.

## 12. Delivery plan, ownership and capacity management

IMPLEMENTATION_ROADMAP.md is the current approved planning baseline. The dates and roles below remain target milestones and proposed assignments, not capacity commitments; the revised roadmap starts offline domain work earlier.

Team capacity is not yet confirmed. The holiday period is reserved for optional independent work. Dates are proposed milestones, not capacity commitments; no critical work depends exclusively on the holiday period. The project is due on 2027-01-14.

| Dates | Milestone | Exit condition |
| --- | --- | --- |
| Dec 11–13 | MVP review and critical spikes | Resolve real-data, inference and MCP/orchestration risks or document blockers and decisions. |
| Dec 14–16 | Architecture and foundations | Gemini independent review; approved stack/ADRs and shared contracts; minimal repo, fixture flow, CI and domain issues ready. |
| Dec 17–23 | Parallel domain delivery | Specialists and coordinator integrate incrementally; each domain has real tool retrieval and contract tests; minimal UI in progress. |
| Dec 24–27 | Core integration milestone | Target: one usable full-domain real run, one cooperative scenario, validated costs, real events, basic workspace and repeatable fixtures. Freeze interfaces before holiday. |
| Dec 28–Jan 3 | Independent work window | Optional independent, already specified tasks only; no critical-path work assumed. |
| Jan 4–8 | Core completion and Should features | Finish remaining Must items first, then map, export, richer chat and other Should items as capacity permits. Freeze feature scope by Jan 8. |
| Jan 9–11 | Stabilization and evaluation | Run release gates, fix issues, capture sanitized live evidence, verify fresh setup. |
| Jan 12–13 | Presentation and delivery prep | Rehearse live/demo fallback, finish README and presentation, tag release candidate. |
| Jan 14 | Delivery | Submit required artifacts and present the validated release. |

### 12.1 Proposed team responsibilities

| Owner | Primary responsibility | Independent deliverables |
| --- | --- | --- |
| Tech Lead | Architecture, shared contracts, coordinator/runtime, backend integration and CI | Core orchestration, resource policy, validation, minimal web shell/form/chat, reviews and final integration. |
| Member 2 | Flight vertical slice | Flight Agent, real-source tool/provider, fixtures, tests, flight UI panel when contracts are stable. |
| Member 3 | Accommodation vertical slice | Accommodation Agent, property/price tools, fixtures, tests, stay UI panel when contracts are stable. |
| Member 4 | Sightseeing vertical slice | Sightseeing Agent, attraction tools, fixtures, tests, itinerary UI and map if capacity permits. |

Avoid assigning all frontend work to the Tech Lead. Share the common UI shell and generated/typed contracts; domain owners deliver small vertical slices. Cross-review non-architectural PRs; delegate a reviewer before the independent work window and defer breaking contract changes until shared review is available. Rebalance responsibilities after the first spike results and a brief availability check with teammates.

### 12.2 Task and merge policy

Use small GitHub issues with owner, scope, permitted file areas, contract references, acceptance criteria, tests, AI implementation prompt and Definition of Done. Work on short-lived branches. CI and at least one human review are expected before merge. Changes to shared contracts, paid-service policy or architecture require explicit approval. Each contributor must understand and explain their implementation; AI-generated commits alone are not evidence of engineering contribution.

### 12.3 Scope-control triggers

- If a critical spike has not passed by Dec 13, focus on that risk rather than comparing additional frameworks or polishing UI.
- If shared contracts are not stable by Dec 16, reduce the initial vertical slice and unblock independent domain tasks with fixtures.
- If the full core is not integrated by Dec 27, defer all Could and non-essential Should work until Must features are stable; do not assume holiday recovery capacity.
- If the core release gates are not green by Jan 8, stop optional feature work and prioritize verification, documentation and the smallest academically acceptable release.
- Any missed Must gate is an explicit release risk, not a passed acceptance check. Record the decision, owner and professor clarification where applicable.

## 13. Deliverables and readiness for Codex

### Required for academic release

- Working English-language application with the central coordinator and three LLM specialists, real tools and an observed cooperative flow.
- Public-ready Git repository (publication timing subject to course rules), source manifests and third-party notices where required.
- README with local setup, demo versus real mode, credentials guidance, limits and known gaps.
- PRD, this MVP scope, architecture document/diagram, accepted ADRs, shared contracts and test/eval evidence.
- Minimal CI, deterministic test suite and reproducible demo data.
- English presentation with real demonstration evidence and labelled contingency mode. A formal report is conditional on the course requirements.

### Target portfolio deliverables

Map and portable export, a refined workspace, clean setup (preferably containerized), screenshots, a concise demo video and honest evaluation results. These are secondary to the mandatory release gates.

### Before production implementation

The Tech Lead has approved the Draft 2 design and offline foundation after the laboratory and Gemini review. Confirm remaining academic conditions, verify the product lock, implement and review shared contracts before parallel domain integration, and satisfy live gates before authenticated work. Prepare AGENTS.md, a prioritized issue backlog and task-level prompts for Codex and teammates. Technical spike work may precede the final architecture; production features must not assume unresolved provider access or technology choices. No requirement or ADR may be silently invented by a coding agent.

## 14. Assumptions, open decisions and known risks

| ID | Decision / risk | Status and next action |
| --- | --- | --- |
| OPEN-01 | Single city, 2–14 days, 1–4 adults, round-trip only | Approved. EUR default soft party budget; Rome-first supported coverage. |
| OPEN-02 | Exact live flight/hotel offer requirements | Professor's brief requires actual sources but does not state real-time pricing. Clarify acceptance of indicative real flight data and real hotel catalog results when live rates are unavailable; verify actual source coverage. |
| OPEN-03 | Real MCP requirement and custom server | Approved project Must; one modular local read-only stdio MCP server, subject to product lifecycle and accounting tests. |
| OPEN-04 | Core chat, map/export and variants prioritization | Approved: changed sightseeing interests is Must; map and rights-permitted export are first optional features; variants remain Could. |
| OPEN-05 | Free provider eligibility, regional terms, retention, quotas | Unverified on team accounts. Validate in SPIKE-01/02; do not assume chat subscription benefits or rely on paid trial access. |
| OPEN-06 | Local catalog scale and estimation calibration | Start with representative licensed subsets; no massive data import or estimation engine is mandatory. Calibrated price estimates require evidence and legal use rights. |
| OPEN-07 | Provider/framework/SDK versions and runtime compatibility | Stack accepted in ADRS.md; Groq 120B provisional; exact compatible product locks and live enablement remain to validate. |
| OPEN-08 | Team availability and skills | Unknown except Tech Lead vacation. Confirm practical availability, assign owners and rebalance after spikes. Dates are targets, not commitments. |
| OPEN-09 | Course rules and publication | Confirm report requirements, public repository timing, AI-assisted development disclosure and whether custom MCP/data-source fallback meet assessment expectations. |
| OPEN-10 | Resource limits, evaluation thresholds and session lifetime | Approved initial caps and provisional targets in BR-07; active sessions 60 min idle / 4 h absolute, capped by source permissions. F03 must resolve safe deadline feasibility; live approvals remain pending. |

## 15. Approval and change control

Status is **Accepted for offline foundation** on 2026-12-12. The approved decisions are recorded in APPROVAL.md; ADRS.md and AUDIT.md retain evidence and qualifications. Do not restart general technology research without a concrete blocker. No release gate is certified by design approval. Changes to Must requirements, academic compliance, cost limits, provider permissions or deadline must be explicitly reviewed and recorded. Should/Could features may be deferred transparently as capacity changes.

| Role | Approval |
| --- | --- |
| Tech Lead / Product Owner | Approved scope and Draft 2 design for offline foundation, 2026-12-12 |
| Independent Gemini review | Completed; Draft 2 dispositions accepted by human (REVIEW_DISPOSITION.md) |
| Academic clarification, if needed | Pending |
