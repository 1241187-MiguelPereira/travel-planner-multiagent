# Architecture decision records

**Status of ADR-001 through ADR-008:** Accepted design baseline for offline foundation, 2026-12-12. Provider enablement, product validation and interface freeze remain conditional; see APPROVAL.md. **Date:** 2026-12-12. **Decision owner:** human Tech Lead. Evidence baseline: lab `3f996f2da967cee54ee6e893f2180b20253f3268`. AUDIT.md contains qualifications. Review disposition is in REVIEW_DISPOSITION.md. ADR-002/008 retain their decisions; other records amended. Human approval of the revised architecture was received on 2026-12-12. Keep evidence and residual conditions unchanged.

## ADR-001 — Modular local application, one backend worker

**Context:** Four students, EUR 0, short deadline, local portfolio/academic delivery. Integration successfully passed a single-process async service boundary; state remained process-local.

**Decision:** Modular monolith: FastAPI backend + React/TS/Vite UI, one local backend worker, one managed stdio MCP child per admitted run, one live run at a time, bounded cleanup/reap and conservative crash accounting. Domain ownership via modules, not microservices. Start with one product backend lock and one npm lock. Use native local launch first.

**Alternatives:** Distributed services, agent-to-agent networking, separate job broker, serverless hosting; reject for present scope because no demonstrated scaling need. Streamlit/Gradio contingency only if React foundation fails materially; existing WEB evidence favors current stack.

**Consequences:** Simpler ownership and shared budget/state; no horizontal scaling, restart recovery or production hosting claim. Test child process cleanup and platform compatibility. Optional Docker later. Revisit only when a release need cannot be met locally.

## ADR-002 — PydanticAI + asyncio and deterministic supervisor policy

**Context:** ORCH-01–09 passed, including live assignment/selection/replanning with two specialists and synthetic data; failure isolation/concurrency tested offline. No LangGraph comparison required under SPIKE-03 §7.1.

**Decision:** PydanticAI Slim with typed outputs, asyncio bounded coordinator runtime and immutable candidates. Add third real specialist for MVP. Coordinator participates in assignment, dependency resolution and composition; code enforces task scope, source facts, resource policy and final correctness.

**Alternatives:** LangChain/LangGraph, CrewAI or custom unrestricted agent loop. LangGraph retained as contingency, not claimed inferior by benchmark; extra framework adds integration effort without a current blocker. Avoid open-ended debate.

**Consequences:** Small custom state/validation code, explicit concurrency and cancellation. Must test four-agent fixture, failure isolation and real full-domain run. Framework-specific objects isolated. Revisit if typed interoperability or bounded lifecycle fails.

## ADR-003 — Provisional Groq GPT-OSS 120B and explicit context

**Context:** Original 20B auto/required and 120B compact-context smoke failed; separate 120B named JSON probe passed L01/L11. SPIKE-03 succeeded with seven real requests. Full screening BLOCKED/NOT_RUN; no tested fallback; historical billing/dashboard reconciliation pending.

**Decision:** Use `openai/gpt-oss-120b` as provisional primary through a small reviewed inference adapter. Explicit normalized context, coordinator-approved scoped discovery, deterministic argument binding, strict structured output for substantive decisions; select IDs rather than recreate facts. Five normal model calls is a design target; focused production-schema evaluations do not complete the original comparison. Preserve original failures and thresholds. No automatic secondary or paid routing.

**Alternatives:** 20B with explicit context remains untested, Cloudflare unvalidated, other providers deferred. Do not claim a head-to-head winner. Consider a separate free-only fallback (Should S06) only when capacity or availability justifies it.

**Consequences:** Single-provider dependency and unknown general reliability. Deterministic validation and partial failure handling mandatory. Current eligibility/terms, quotas and cost must be reconciled before live use; representative production evals later. Revisit on materially insufficient coverage, quota or verified provider change.

## ADR-004 — Real local MCP and scoped deterministic dispatch

**Context:** Official MCP SDK 1.30.0 bundled FastMCP stdio list/call/result proven with two tools; typed model intent mapped to local RPC, not native tool-call leg in SPIKE-03.

**Decision:** One modular read-only MCP server with three domain tools, actual client/server transport and scoped validation. Backend owns shared authorization/counters; child receives an explicit typed per-provider allowance and only necessary credentials. Reserve in parent before dispatch; enforce each source attempt in child; validate accounting, conservatively retain uncertain allowance on crash, terminate and reap. No unverified reliance on MCP metadata extensions. Keep provider normalization inside tools/adapters.

**Alternatives:** Plain in-process Python tool calls alone do not satisfy project MCP goal; separate hosted MCP or arbitrary third-party servers introduce cost/permissions; external Tavily MCP not required because scoped Tavily adapter can be exposed through own server.

**Consequences:** Process lifecycle and local transport failure need explicit tests; default sandbox stalled in lab, host cleared-env tests passed. Product portability and tool-source accounting must be verified. No broad shell/SQL/network tools. Keep native tool calling as an optional implementation alternative, not mandatory if typed intent meets behavior.

## ADR-005 — Real-source strategy, Rome-first, rights-aware catalog

**Context:** DATA-01–09 passed in Rome, limited return alternatives and hotel stay totals, OSM static places + OurAirports FCO; Tavily official-source leads. No broader coverage or current inventory guarantee.

**Decision:** SerpApi flights/stays, SQLite-backed licensed local OSM catalog and airport/city lookup, Tavily bounded enrichment. Rome first, seed OPO/FCO and independently verified zones, expose local origin lookup, expand validated coverage incrementally. Distinguish retrieval, age, uncertainty and availability. Dynamic offer retention off by default; separately approve model transfer, display, retention, revision reuse and export. Enforce expiry and permissions on every read/revision/export and invalidate dependent totals. Original quote scope immutable.

**Alternatives:** Massive Overture/OSM import, Overpass runtime dependency, Aviasales indicative fallback, synthetic market data. Defer first two (untested/failures), indicative only after rights and academic approval where needed; reject synthetic as real and unsupported estimates.

**Consequences:** Limited coverage and potential source-terms gate. Need actual origin airport and city resolution, source manifests, derivative database licence review, immutable normalized facts. Revisit on source access loss; no silent substitution with demo.

## ADR-006 — Versioned contracts, REST/SSE and bounded state

**Context:** WEB-01–07 passed standalone; integration API delivered 32 real events/replay under same ID. Frozen contracts incompatible (two-event callback vs rich stream, three cards vs flight/visit). Integrated browser/failure injection not run.

**Decision:** One canonical Pydantic domain/API contract, generated OpenAPI TS and separate SSE schema/types. Single run ID and sequence, typed RunView/clarification/outcomes, atomic result/terminal event, ownership/idempotency/replay and per-plan active revision guard. Keep distinct enum families; explicit expiry/evicted-cursor behavior. In-memory bounded active plan store for Must, licensed catalog in SQLite; durable session recovery optional with data rights. One supported typed chat edit first.

**Alternatives:** WebSockets, polling-only, direct model-to-browser messages, database-first event sourcing. SSE validated for one-way events; REST commands sufficient. Persistent raw offers unsafe without permission.

**Consequences:** Restart loses active plans initially; explicit expiry/unavailable UI. Need integrated UI and failure/reconnect tests; no duplicate execution. Approved session defaults: 60 minutes idle / 4 hours absolute, subject to shorter permitted source lifetimes. Revisit only for justified durable recovery/multi-worker requirement.

## ADR-007 — Free-only shared budget and hard validation

**Context:** Historical accounting requires reconciliation; live orchestration took 183.236 s, largely due to local pacing. Full MVP baseline 90 s not demonstrated. Travel data rights and current account restrictions matter.

**Decision:** Shared atomic per-run/provider reservations, bounded prompt/result sizes, caps 12/6 model and 12/6 tools (full/revision), one automatic replan, conservative current account windows, zero hidden retries. One operator/live budget authority and one live run initially; durable non-secret accounting metadata, not source payloads; exclusive ledger handoff, no reset on restart. Fail closed on unknown exposure; validated partial results on exhaustion. Retain the approved provisional 90 s baseline until safe pacing/call design is tested or the human explicitly approves a change. Retain 360 s as lab exception only. Deterministic money/time/source checks, no unknown-as-zero.

**Alternatives:** Remove pacing, trust model to enforce costs, treat all reported unused reservations as immediate provider quota, approve long timeout silently. Reject for zero-cost and integrity requirements. Use five-call normal design via deterministic discovery; stage-specific upper bounds based on actual serialized requests, never the mean. Test admission and deadline with normal and replan critical paths. No fixed TPM threshold asserted.

**Consequences:** May reject or degrade requests when quota/rights/deadline incompatible. Foundation must test admission and actual estimator, and human approve any new live envelope. No automatic fallback. Revisit policy based on verified rate semantics and measured production workload, not speculative headroom.

## ADR-008 — Fixture-first engineering, independent reproduction, selective lab reuse

**Context:** SPIKE-05 local clean backend verification passed four required checks; independent REP-03 not run, no clean second-machine frontend, Docker/CI optional not run. Lab is intentionally disposable.

**Decision:** Separate product repo after review. Port inspected reusable code/tests, one Python and npm lock, no-key offline CI, generated contract drift checks, native launch and browser smoke. Explicit demo/live modes and evidence register. Teammate verifies lab handoff now and product release independently before G07. GitHub Flow, one human review, small domain issues, shared contract changes approved by lead.

**Alternatives:** Convert entire lab into product, require Docker from day one, rely on live demos/AI-generated reports. Reject because fixed fixtures, multi-locks, local path coupling and unverified infrastructure would become production debt. Docker remains Should if native path proven.

**Consequences:** Some deliberate porting effort; team can work independently after contract freeze. Verify locks on target platforms, source/licence/secret scans, course rules and collaboration permissions before publication. No paid runners or external APIs in standard CI.
