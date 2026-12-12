# Travel Planner — project context

**Version:** 1.0 | **Updated:** 2026-12-12 | **Status:** Draft 2 approved by the human Tech Lead for offline foundation; executable contracts, live enablement and release gates pending. Read this first for project orientation; canonical requirements are MVP_SCOPE.md, APPROVAL.md, accepted ADRs and CONTRACTS.md (wire freeze pending). Do not treat this summary as release approval.

## Mission and constraints

Academic project: a travel planner where a city and visit dates lead to a plan composed by one central LLM coordinator and three LLM specialists (flights, accommodation, sightseeing) searching actual service sources. MCP preferred by professor and accepted as an explicit project Must. Secondary goal: high-quality public-ready internship portfolio. Four students, including one Tech Lead. Deadline 2027-01-14. Team capacity and assignments remain to be confirmed. All product content, code, tests, docs and presentation English. EUR 0 additional cost; no GPU or paid APIs/trials/hosting. No public push before course/data-rights/secret review.

## Approved scope

One destination city, 2–14 days, 1–4 adults, round-trip flights, optional soft EUR-default party budget, selected domains only, no accounts or booking. These boundaries were approved on 2026-12-12. Changed sightseeing interests is the first mandatory chat edit; Rome is the first validated destination. Must: all four agents, actual sources in all domains, real MCP, visible cross-agent cooperation, deterministic validation/budget, one chat edit, real events, failure/limit handling, labelled offline demo, CI and reproducibility. Should: map, JSON/print export, richer edits/UI, approved secondary model, recovery, Docker/browser smoke. Could: full plan variants and broader coverage. Do not cut core integrity or real-source gate for polish.

## Experimental evidence (not product implementation)

Lab baseline `3f996f2da967cee54ee6e893f2180b20253f3268` on integration branch; fixture integration `6950bab691c248f34462336acc2b16e8b6bf63ef`. Independent lab and future product repository must remain separate.

- SPIKE-01 PASS Rome only: Bounded source retrieval; EUR 0 human-confirmed for this experiment. Two priced complete round-trip alternatives from one outbound, ten dated stay totals, 26 local catalog rows (12 hotels, 12 attractions, Rome and FCO). Overture/Overpass not validated. Availability/future hours unknown; product terms/retention unresolved.
- SPIKE-02 provisional Groq 120B: 3 failed compact-context probes preserved; named JSON L01/L11 passed, original full comparison BLOCKED/NOT_RUN. Cloudflare not run. No general accuracy or fallback claim.
- SPIKE-03 ORCH-01–09 PASS: 7 live Groq calls, 2 real MCP stdio calls, synthetic travel facts, 32 actual events, one replan preserving f_late and changing a_museum to a_day2. Total 183.236 s; 3.941 s summed client call latency. Approved 360 s lab deadline only. Historical usage and cost reconciliation remains a prerequisite for further live use; detailed accounting is retained locally.
- SPIKE-04 WEB-01–07 PASS standalone fixture UI, REST/SSE, generated types, session isolation and replay. Map NOT_RUN.
- Integration PASS fixture API only, fixed Rome input, unsupported accommodation; one invocation and replay; integrated browser/failure injection NOT_RUN. SPIKE-05 local REP-01/02/04/05 PASS; REP-03 teammate NOT_RUN, Docker/CI NOT_RUN. Lab handoff prepared, not independently reproduced.

## Accepted technical direction

FastAPI + React/TS/Vite, PydanticAI + asyncio, official MCP SDK local stdio, Groq `openai/gpt-oss-120b` provisional, explicit structured context, typed intents/ID decisions and deterministic validators. SerpApi flight/stay, licensed SQLite catalog (OSM/OurAirports), Tavily enrichment; Rome first. In-memory bounded session/run store, canonical REST/SSE contracts, one execution ID/sequence. No auto paid/fallback or silent demo substitution. Python 3.12 and uv, npm, no-key CI, locked native setup; optional Docker/Leaflet after core. Independent critique retained stack; revised design targets deterministic discovery plus five normal model calls, single live run, immutable date/party quote scope, typed run/revision outcomes, origin lookup, source permission/expiry projection and crash accounting. Design approved for offline foundation; no latency proof yet. Session bounds: 60 min idle / 4 h absolute, subject to shorter source permissions. Model/tool caps 12/6, one replan, no initial retries.

## Next actions and owners

1. Human: confirm provider dashboard/cost, course requirements and team availability; share lab teammate handoff privately with one teammate. REP-03 remains pending until actual evidence.
2. Draft 2 approved; approval record and accepted baseline prepared. No extra generic review round required. Begin scoped F01 and minimum F02 domain contracts; no secrets or live calls. Review exact schemas before teammates implement against them.
3. Lead: separate product foundation, canonical contracts, shared policy/latency tests, coordinator, session/SSE and CI. Three colleagues: flight, accommodation and sightseeing vertical slices (agent + tools + tests + UI). Start offline normalizers/catalog after domain schema agreement; delegate workspace if skills permit; confirm peer review backup. Stable interfaces and one reviewer per PR.
4. First full real product run by Dec 27 target (Jan 4–6 contingency only), all four agents and real sources; release gates G01–G08 before Jan 14. Product 90 s baseline remains unresolved under old 4,000-reserved-token/min pacing; 360 s lab exception is not product approval. No additional generic benchmark needed now.

## Rules for coding agents

Read approved scope/architecture/contracts and assigned issue. Work within allowed paths, smallest correct change, English, tests offline by default. Never inspect credentials, enable billing, bypass quotas, persist unauthorized provider data, fabricate facts/events, silently change contracts or approve your own ADR. Report exact commands, evidence modes, results and unresolved issues. Live tests separately human-authorized. Preserve the authoritative ledger; no duplicated accounting or copied ignored lab artifacts. Use actual reports, not a summary, for disputed claims.
