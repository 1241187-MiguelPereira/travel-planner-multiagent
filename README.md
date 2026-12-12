# Multi-Agent Travel Planner

**Status: in development — approved architecture and engineering foundation.**

A local-first travel planning application designed around four cooperative LLM agents, real-world travel data and the Model Context Protocol (MCP). A central coordinator assigns tasks to flight, accommodation and sightseeing specialists, resolves dependencies and composes a validated trip plan.

The project is developed by a four-student team as an academic software engineering project. Initial supported coverage is Rome; wider coverage depends on verified data sources. The initial scope supports one destination, 2–14 days, 1–4 adults, round-trip flights and an optional total-party budget. No booking or payment.

## Architecture

```mermaid
flowchart TD
  UI[React / TypeScript workspace] --> API[FastAPI + REST / SSE]
  API --> C[LLM coordinator]
  C --> F[Flight agent]
  C --> H[Accommodation agent]
  C --> S[Sightseeing agent]
  F --> M[Scoped local MCP tools]
  H --> M
  S --> M
  M --> D[Approved travel sources and SQLite catalog]
  F --> V[Deterministic validation and budget]
  H --> V
  S --> V
  V --> C
```

Planned stack: Python 3.12, PydanticAI, asyncio, official MCP SDK, FastAPI, React, TypeScript, Vite and SQLite. Groq GPT-OSS 120B is provisional; source and model enablement are subject to policy, quota and verification. The system is designed for bounded cooperation, strict data contracts, explicit provenance, partial results and real execution events. Development uses offline fixtures by default and targets zero additional cost.

## Development progress

The feasibility laboratory and independent architecture review are complete with documented limitations. The separate product repository starts with the accepted design; it does not yet contain a runnable application or verified product release. Experimental MCP and fixture results do not establish an integrated four-agent live travel planner. The initial engineering task establishes reproducible native setup, locked dependencies and shared contracts. Actual installation, test and launch commands will be added when implemented.

Follow [issues](https://github.com/1241187-MiguelPereira/travel-planner-multiagent/issues) and [milestones](https://github.com/1241187-MiguelPereira/travel-planner-multiagent/milestones) for current work.

## Design and engineering documentation

- [MVP scope and release gates](docs/MVP_SCOPE.md)
- [Architecture](docs/ARCHITECTURE.md) and [architecture decision records](docs/ADRS.md)
- [Shared domain and API contracts](docs/CONTRACTS.md) — executable schemas pending
- [Implementation roadmap](docs/IMPLEMENTATION_ROADMAP.md)
- [Feasibility evidence and limitations](docs/AUDIT.md) and [review disposition](docs/REVIEW_DISPOSITION.md)
- [Approval and open conditions](docs/APPROVAL.md)
- [Contributing](CONTRIBUTING.md) and [engineering instructions](AGENTS.md)

## Data, safety and licensing

No credentials, live provider payloads or restricted datasets are included. External-source permissions, free-only eligibility and runtime limits must be approved before live use. No public hosted service is implied by a public source repository. A project license has not yet been selected; third-party licenses and attribution obligations remain applicable. Academic publication and AI-use disclosure requirements must be respected.
