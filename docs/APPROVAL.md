# Human approval — Architecture v1.0

**Date:** 2026-12-12. **Authority:** human Tech Lead.

The human explicitly approved all six decisions of Architecture v1.0 Draft 2 and authorized proceeding with offline foundation of a separate local product repository. This records that decision, not a new experimental result or release certification.

## Accepted decisions

1. **MVP boundaries:** one destination city, 2–14 inclusive days, 1–4 adults, round-trip flights, optional soft total-party budget with EUR default. Rome is the first validated destination, not a worldwide coverage guarantee.
2. **Stack:** Python (3.12 initial product lock), PydanticAI + asyncio, provisional Groq GPT-OSS 120B, real local MCP, FastAPI, React, TypeScript, Vite, SQLite catalog. ADR-001–008 accepted as the offline design baseline, with their stated conditions.
3. **Product priorities:** actual MCP is mandatory; the initial M10 edit changes sightseeing interests; map and rights-permitted export are the first optional features. All M01–M17 and G01–G08 remain release requirements.
4. **Execution:** five normal model calls as a design target; hard limits of 12 model and 12 tool attempts per full run, 6 model and 6 tool attempts per revision, one automatic replan, zero initial retries. Keep the 90-second provisional baseline and 30-second target; F03 must establish safe admission and pacing. The 360-second exception was experimental only.
5. **Storage:** bounded in-memory active sessions (60 min idle / 4 h absolute, subject to shorter source permissions), SQLite licensed catalog and separate durable non-secret quota accounting. No unapproved persistence or transfer of dynamic offers.
6. **Implementation:** create the separate local product repository and proceed with scoped offline foundation. Public dependency installation and official documentation access are permitted only as needed and at no additional cost. No authenticated API calls, billing activation, secret access, remote creation/push or publication.

## Document authority and history

- MVP_SCOPE.md is the accepted scope baseline; the original v0.1 is preserved in the separate local architecture archive.
- ARCHITECTURE.md and ADRS.md are accepted design decisions. CONTRACTS.md is the accepted design specification, not yet executable or frozen; F02 must resolve and test precise types.
- IMPLEMENTATION_ROADMAP.md is the current planning baseline. The initial local work is F01 and the minimum F02 domain slice. Other tasks require scoped instructions. Team names, capacities and peer-review arrangements are still unconfirmed.
- AUDIT.md and REVIEW_DISPOSITION.md summarize the evidence and critique. TECHNICAL_SPIKES.md is the public evidence index; the original protocol and review materials are retained in the separate local archive. They do not authorize new experiments.
- The laboratory remains separate. Reference commit: `3f996f2da967cee54ee6e893f2180b20253f3268`; integration: `6950bab691c248f34462336acc2b16e8b6bf63ef`. Read only selected tracked code, locks, reports and synthetic fixtures for reviewed reuse; do not copy ignored local artifacts or the historical ledger.

## Still open

- No product implementation or product test has yet run at this baseline. Do not mark F01–F05 or G01–G08 as passed until supported by actual evidence.
- Full SPIKE-02 comparison remains BLOCKED/NOT_RUN. Groq 120B is provisional; Cloudflare and secondary fallback are unvalidated. Historic Groq accounting is retained locally; usage and additional charges need reconciliation before any live run.
- Before each live capability: current free-only account/region/use terms, permissions to transfer data to a model/display/retain/reuse/export, catalog licences, fresh quotas, exclusive accounting handoff, safe deadline admission, tests and separate human batch approval. No silent paid or synthetic fallback.
- Independent lab REP-03 remains NOT_RUN; product release reproduction and CI remain mandatory. Course report/publication/AI disclosure and any indicative-flight academic fallback need human/professor clarification. No remote sharing before relevant permission.

This initial architecture approval did not grant release, publication, live-provider or automatic scope-change authority.

## Subsequent repository and collaboration decision — 2026-12-12

The Tech Lead subsequently selected a public GitHub development repository, `1241187-MiguelPereira/travel-planner-multiagent`, and established GitHub Projects, issues and milestones. The original offline-only implementation scope is unchanged. The public documentation edition omits personal availability details, account-level usage records and archived review materials; the complete original seed remains local. Public visibility is not permission to publish restricted materials: confirm course rules, source rights and secret review before publishing repository contents. Human authorization is required for pushes, merges and changes to repository settings. Commit authorship uses actual human contributors' configured identities; AI co-authorship trailers are prohibited. Any required academic AI-use disclosure remains mandatory. No authenticated travel/model API calls, live enablement, release approval or spending is authorized.
