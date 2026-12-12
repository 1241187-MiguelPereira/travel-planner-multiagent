# Independent review disposition — Draft 2, accepted

**Date:** 2026-12-12. **Status:** amendments accepted for offline foundation by the human Tech Lead on 2026-12-12. Implementation proof remains pending (APPROVAL.md). No new tests, live calls, account/terms checks or code audit were performed. Historical lab evidence and original MVP/spike protocol are unchanged. The Gemini review is a design critique, not evidence of product defects already observed in code.

## Verdict

Revise before foundation; retain the selected stack. The revised design can be approved for offline foundation separately from live-provider enablement. None of the product release gates is certified by this review. Resolve the following findings through the specified implementation tests, rather than a new generic benchmark. Approval means agreement with the design and work packages, not acceptance of unexecuted tests.

| Finding | Disposition | Amendment and closure evidence |
|---|---|---|
| F-01 BLOCKER | Accept with correction | Five normal model calls (assignment, three specialists, composition); seven for a single-specialist replan if two extra decisions are needed. Multiple affected domains must fit the one-cycle and 12-call cap. At old pacing even five calls require at least two minute boundaries. No safe token limit derived from the observed mean; no universal 5,000 TPM threshold. F03 injected-clock tests with bounded actual schemas, critical path and conservative provider accounting; keep 90 s baseline pending proof or explicit change. |
| F-02 BLOCKER | Accept gaps, not casing claim | Define RunView, clarification and revision outcomes, bounded record fields, GeoPoint, interest categories. Preserve original uppercase evidence kinds and lowercase lifecycle enums intentionally; mixed enum families are not a serialization defect. F02 schema and generated UI tests. |
| F-03 BLOCKER | Accept | Dated accommodation search waits for selected flight windows when available; immutable original quote scope and derived EffectiveStay separate. Invalidate incompatible quote; one bounded replan or partial. T16. No booking occurs. |
| F-04 BLOCKER | Accept; distinguish gates | Reconcile historical Groq use/cost and approve actual source and model data policies before live use, not before keyless coding. Field permissions include model transfer, display, retention, revision and export separately; deny unknown, expire derived costs and project on read. T20. |
| F-05 MAJOR | Accept with timing correction | Start colleagues on fixtures/catalog and normalizers once the domain contract slice is agreed; delegate workspace to a capable peer if available. Keep Dec 27 full live target; Jan 4–6 is contingency, not planned postponement. Team availability and reviewer names not known. |
| F-06 MAJOR | Accept | Seed verified origin OPO and destination FCO and Rome first; add KRK or other airports only with source evidence. Independent origin lookup endpoint. Airport time zone verified separately; do not assume OurAirports has IANA metadata. T21. |
| F-07 MAJOR | Accept with stricter coverage | Explicit quote room/adult/date coverage; exact requested scope or independently supported scaling. Query party size alone does not establish quote or occupancy coverage. T17. |
| F-08 MAJOR | Accept simpler lifecycle | Retain tested per-run stdio child and one admitted live run. Parent reserves per-provider vector before dispatch; child validates and enforces bounded allowance before each external attempt. Use explicit typed internal envelope; no assumption that SDK `_meta` is available. Crash consumes uncertain reservation; bounded cleanup/reap; T18. |
| F-09 MAJOR | Accept with boundary correction | Atomic idempotency before active-revision lock and stale-version check for new submissions. Replay valid if cursor equals oldest retained sequence minus one. 410 only for older cursors or known expired own run; future cursor 422. Key retention bounded to session, not 24 h. T19. |
| F-10 MINOR | Partially accept | Use closed per-domain factual path vocabulary, not arbitrary strings or broad groups that conflate facts with differing rights. Domain panel props use generated types; no extra hand-maintained frontend DTOs. F02 contract tests. |

## ADR recommendations

ADR-002 and ADR-008 retain their decision (proposed acceptance). ADR-001/003/004/005/006/007 amended in ADRS.md. All eight design decisions are accepted for offline foundation as of 2026-12-12; their stated conditions remain. No claim that LangGraph or 20B are empirically inferior; no requirement to rerun all L02–L14 on a changed workload. Selected-model evaluations use representative production tasks and new denominators; preserve the original comparison BLOCKED/NOT_RUN.

## Pacing arithmetic and acceptance

At two fixed reservations per rolling minute, N calls need at least floor((N-1)/2) minute boundaries: five -> 120 s; seven/eight -> 180 s; twelve -> 300 s, before transport, dependency and startup overhead. The 183.236 s observation is consistent with the seven-call schedule. 3.941 s is summed client-measured call latency, not pure model inference; 179.295 s is remaining elapsed time, not a separately measured sleep total. The measured average token use per call is an observation, not an upper bound. The 90 s product baseline is not itself a specific numerical G05 threshold, but must be honored if configured. A tighter call graph helps but does not prove that the deadline is feasible. F03 must simulate both normal and replan critical paths, include external/MCP budgets, test refusal/partial outcomes, and demonstrate bounded prompt/output sizes. If infeasible, propose a documented deadline change with evidence and human approval; 30 s remains a target, 360 s was lab only.

## Gates and human decisions

**A — before offline foundation:** approve scope and revised ADRs/contracts, approve separate local product repo and fixture-only work. No API credentials, provider calls, billing changes or publishing. Confirm team availability as early as possible; unknown availability does not prevent the lead's local offline work. Start lab REP-03 in parallel, not a replacement for release G07.

**B — before live product execution:** human verifies free eligibility, EU/academic use, actual quota and window, provider display/model-transfer/retention/reuse/export permissions, approved catalog licences, historic Groq reconciliation and current caps. F03 admission must fit the configured deadline (or a separately approved revised deadline); product tests pass; explicit bounded batch approval. A source may be disabled if any required use is not allowed. No paid fallback.

**C — before release:** G01–G08, professor clarification if real indicative fallback is necessary, course report/publication/AI disclosure rules, independent product reproduction and CI. Confirm publication rules before remote sharing, not only before public release.

### Approved human decisions (2026-12-12)

- Single destination; 2–14 inclusive days, 1–4 adults, round-trip only; EUR default soft total-party budget; Rome-first supported coverage, no worldwide completeness claim.
- Keep real MCP as Must; changed sightseeing interests is the first mandatory chat edit; map and rights-permitted export are first optional product features, all stretch deferred.
- Approve deterministic discovery and five-call normal full-trip design, retain 12/6 hard attempt caps, one replan, no initial retries; retain 90 s baseline and 30 s target pending F03, with no silent deadline or rate-limit increase.
- Approve bounded in-memory active sessions (60 min idle, 4 h absolute maximum, subject to shorter source permissions) and SQLite licensed catalog. Approve local accounting metadata persistence separate from source payloads.
- Approve the revised architecture for **offline foundation only** and a separate local product repository. This original architecture approval did not authorize remote publishing; see the subsequent repository decision in APPROVAL.md. Domain names/owners and peer reviewer remain proposals until agreed.

Required implementation proof is listed in CONTRACTS.md and IMPLEMENTATION_ROADMAP.md. Exact runtime versions and all tested statuses will be recorded from the product lock and actual execution, not assumed from the lab.
