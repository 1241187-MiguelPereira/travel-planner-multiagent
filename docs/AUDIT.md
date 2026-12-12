# Cross-spike audit and decision register

**Status:** report-derived audit; Draft 2 design accepted for offline foundation | **Date:** 2026-12-12 | **Owner:** Tech Lead

## 1. Basis and limits

The supplied review bundle identifies lab commit `3f996f2da967cee54ee6e893f2180b20253f3268`. It contains the original MVP and spike protocol, six Markdown reports (including integration), the teammate handoff and a tracked tree listing. It does not contain implementation bodies, lockfile contents or the referenced JSON reports. The observations below are report-derived, not a new independent execution or code audit. The original source documents and complete audit are retained in the separate local architecture archive; this public edition omits account-level accounting and personal planning details. File paths in evidence references refer to the lab commit, not files necessarily present in this review package.

## 2. Evidence and limits

| Experiment / lab report | Observed result | Decision supported | Not established |
|---|---|---|---|
| SPIKE-01 (`reports/SPIKE-01.md`, DATA-01–09) | PASS for Rome; Bounded source retrieval; EUR 0 confirmed by human for the data experiment. 10 accepted outbound rows of 12, 2 matched priced round trips from one outbound; 10 relevant hotels of 20 returned, all with stay-total EUR rates; 6 property links. 12 culture/history attractions, 12 accommodation catalog records, 1 Rome city and 1 FCO airport. 53 deterministic checks. | Rome-first real-source implementation; use documented price normalization and immutable source fields. | General worldwide coverage, OPO catalog lookup, bookability, inventory, future attraction hours, each hotel's tax basis, product retention/redistribution rights. No Overture coverage; two Overpass attempts unsuccessful. |
| SPIKE-02 (`reports/SPIKE-02.md`, consolidated live evidence) | Three failed Groq probes retained: 20B auto unknown rejection; 20B required wrong origin; 120B required wrong destination. Separate 120B named JSON probe passed L01 and L11, 1/1 attempted tool and 2/2 schema/grounded decisions. Limited capability probe; full accounting retained locally. 37 offline tests after final preparation. | Provisional 120B capability choice and explicit structured inputs. | Full comparison BLOCKED/NOT_RUN; planned thresholds 9/10 tools, 13/14 schema and grounded results unchanged. No general accuracy claim or validated fallback. Dashboard/cost reconciliation outstanding. |
| SPIKE-03 (`reports/SPIKE-03.md`, ORCH-01–09) | Execution PASS. Seven real Groq calls, two real stdio MCP calls, 32 events, one selective replan, no repeated search; flight f_late preserved, a_museum replaced by a_day2. Synthetic travel rows. 16 offline tests, including injected failure and concurrency. | PydanticAI + asyncio, official MCP SDK, typed intents and decisions, bounded coordinator. | Not a four-agent real-source run. No live fallback. Live trace lacks Git/runtime stamp; versions/commit attributed to reviewed implementation and offline environment. |
| SPIKE-04 (`reports/SPIKE-04.md`, WEB-01–07) | Standalone fixture PASS: typed FastAPI API, generated TS, real event UI, session ownership, idempotency/replay, both browser launch modes. Five Python tests. WEB-08 map NOT_RUN. | React + TypeScript + Vite, FastAPI, REST/SSE, generated contracts. | No integrated orchestration UI; no automatic reconnect under a real network fault; no persistent state or map. |
| Integration (`reports/SPIKE-03-04-INTEGRATION.md`) | Fixture PASS. API-only, exact Rome 12–16 Feb 2027; one invocation, same UUID, 32 upstream SSE events, replay suffix, preserved f_late and a_day2. Six combined ASGI/web tests, 16 orchestration, five standalone web; frontend regressions on original app. | Single async service boundary; one run identity/sequence; store result before terminal event. | Integrated browser and integrated failure injection NOT_RUN; accommodation unsupported; no dynamic trip input, real inference or real travel retrieval in integrated mode. Default sandbox MCP stalled; host runs passed. |
| SPIKE-05 (`reports/SPIKE-05.md`, REP-01–05) | Local REP-01/02/04/05 PASS: clean 28-file snapshot, 45 hash-verified Python packages, 16+6 tests with loopback only; API smoke and replay. Setup downloaded packages online. | Locked native backend setup and no-key fixture testing. | REP-03 independent teammate NOT_RUN, so overall mandatory reproducibility incomplete. Handoff Linux/Python 3.14; no frontend clean install on second machine; Docker/CI NOT_RUN. |

Do not sum overlapping regression runs as unique tests. Do not convert an experimental pass into a release gate pass. The original LLM protocol has not been fulfilled; the separate capability entry was accepted for SPIKE-03 only. The product still needs G01–G08.

## 3. Quantitative findings

- **Data:** SPIKE-01 return-query price is used once only for a matching round trip, never sum the outbound display and return price. Hotel `total_rate` takes precedence over `rate_per_night`; no extra multiplication of a stay total. These are validated adapter semantics for the observed one-adult/one-room query, not blanket claims for every currency, party or provider response. Source-specific handling must be tested for additional cases. Availability is independent of price.
- **Catalog:** 26 unique rows from a prepared 2025-06-30 Rome OSM extract and OurAirports FCO; 61,339,561 upstream bytes including unsuccessful attempts, 63,546,529 reserved. OSM is ODbL 1.0 with attribution; OurAirports public domain per report. No claim that the extract is current inventory. Review derivative database obligations before redistribution; keep source partitions and manifests.
- **Model:** the grounding probe changed the context formatting, not the validation. This is evidence that explicit fields helped in the tested case, not proof of the exact cause of previous failures or a 120B-vs-20B superiority result. SPIKE-03 uses typed lookup intents mapped to MCP by code; do not describe that leg as native LLM tool-call protocol. The separate SPIKE-02 L01 demonstrated native tool calling with a local fixture.
- **Time:** SPIKE-03 live total 183.236 s; sum of seven client-measured call latencies 3.941 s, median 0.563 s. The remaining 179.295 s is not all measured model inference; rolling reservations explain most. With 2,000 reserved per call and 4,000/minute, seven calls occupy four waves separated by approximately one minute. The 90-second injected-clock test admitted four calls then stopped. A four-agent workflow cannot rely on that unchanged pacing and meet the 90-second product baseline. The 360-second experimental exception is not product approval.
- **Accounting:** historical request, reported-token and reservation records are retained locally and remain authoritative. Reasoning counts are included in output where reported, not added twice. Provider dashboard and additional charges remain unconfirmed in the reports. Do not assume those historical quota snapshots are current. No additional inference requested by this review.

## 4. Decision and risk register

| ID | Risk or open condition | Impact | Owner / closure evidence | Timing |
|---|---|---|---|---|
| R01 | Product-level provider free eligibility, EU/academic/data terms, display, retention, export rights | Critical | Lead + domain owners: current source/account policy record; allowed endpoints and purposes; no paid routing; deny by default | Before enabling each live adapter |
| R02 | Groq historical cost and dashboard reconciliation | High | Account owner records request/token deltas or reporting-window discrepancy and EUR 0 confirmation; keep unknown if not verifiable | Before next authenticated execution |
| R03 | Product deadline versus conservative pacing and larger context | Critical | Lead: injected-clock admission/pacing tests, bounded prompt construction, justified per-call reservation; approve a revised deadline only if necessary | Foundation; before full live gate |
| R04 | All three specialists and real source retrieval in one run | Critical | All domain owners: M03–M08/G02 real recorded run, validated plan, source refs and no fabricated results | By core milestone Dec 27 target |
| R05 | Rome-only source evidence, narrow place extract, origin resolution | High | Domain owners: support Rome first; add authorized airport/city lookup and enough relevant attractions; publish honest coverage; expand only after Rome passes | Foundation/core |
| R06 | Incomplete benchmark and no independently tested secondary | Medium/high | Lead: selected-model evaluations on production contracts within verified free limits; keep fallback disabled until independently approved | Core evaluation, not another lab comparison |
| R07 | Restricted third-party data may conflict with plan revisions/export | High | Lead + domain owners: rights matrix; ephemeral in-session use only if permitted; invalidate expired data; export filter tests | Before live display/revision/export |
| R08 | Integrated browser and failure cases not yet tested | High | Lead + UI owners: generated production API and SSE schema, browser flow and failure/replay test | Foundation/core |
| R09 | Independent reproduction, platform compatibility, CI | High | Teammate: REP-03 using approved private snapshot; lead: no-key CI and fresh product release reproduction | Start now; release G07 mandatory |
| R10 | Team capacity, course publication/report/AI rules | High | Human lead confirms roles, available OS, review backup, professor/course requirements | Before role commitments/publication; interfaces frozen by Dec 27 |
| R11 | Prompt injection, unsafe links, untrusted provider content | High | Scoped tools, argument validation, immutable facts, sanitized traces and deterministic adversarial tests T13 | Foundation and each adapter |

## 5. Human decisions and remaining conditions

The approved dispositions are recorded in APPROVAL.md. The table below preserves the review-stage decision proposals; account/source, academic and team conditions remain open where indicated.

| Decision | Proposed disposition |
|---|---|
| OPEN-01: product boundaries | Single destination city, 2–14 calendar days, 1–4 adults, round-trip only; EUR default, optional soft party budget. Rome is the first verified destination, not a silent change to the eventual worldwide-where-covered ambition. Reject/clarify ambiguous or unsupported requests without spending quota. |
| OPEN-02/09: academic interpretation | Confirm required report, publication/AI disclosure and whether real indicative flights or catalog hotels are acceptable if live rates cannot be obtained. G02 remains unchanged in the meantime. |
| OPEN-03: MCP | Keep at least one actual MCP invocation as a project Must; use one modular local read-only server. |
| OPEN-04: priorities | Three primary selectable components. One chat edit (changed sightseeing interests) first; map/export Should; multiple complete variants Could. Budget warnings essential regardless of panel visibility. |
| OPEN-05/06: sources | SerpApi primary for flights/stays, local licensed OSM catalog + OurAirports, Tavily enrichment; rights and broader coverage conditional. No estimates without calibration. |
| OPEN-07: implementation | Proposed ADRs choose tested framework pattern; select exact compatible product locks during foundation; no unsupported version upgrade. |
| OPEN-08: team | Lead owns contracts/runtime/coordinator; three colleagues own one domain vertical slice each. Confirm names, capacity, OS and review backup. |
| OPEN-10: operational caps | Keep 90 s baseline and 30 s target; resolve pacing before real full run. Proposed in-memory session lifetime 60 min idle / 4 h absolute, subject to shorter source permissions. |

## 6. Independent review follow-up

Gemini returned Revise before foundation. REVIEW_DISPOSITION.md records all ten findings and proposed corrections. No new experimental evidence was supplied; observed results, original screening thresholds and open accounting remain unchanged. The old limiter still cannot fit five calls in 90 s; the new five-call design is not a proven latency solution. Before live use, require approved source-to-model/display/retention/revision/export permissions, durable accounting reconciliation, effective stay and quote scope, and tested admission. Before offline foundation, human approval of revised design and scope suffices; no keys or current provider access required. The teammate handoff remains pending independent execution. Add OPO/FCO origin lookup and verified time zones before flight integration.

## 7. Readiness decision

The independent review is complete and the human has approved Draft 2 for offline foundation. Proceed with F01 and the minimum F02 domain slice. No additional SPIKE-02 requests or comparison framework are justified by the present evidence. Prepare the separate local product foundation under the accepted design and scoped offline task authorization. Real provider use is still conditional on R01/R02/R03 and an approved live evaluation envelope. The full academic release and independent reproducibility remain unproven.
