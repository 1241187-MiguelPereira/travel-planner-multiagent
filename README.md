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

The product foundation includes a local health endpoint and a labelled offline screen. The feasibility laboratory and independent architecture review are complete with documented limitations. The planning workflow and executable shared contracts are future work.

Follow [issues](https://github.com/1241187-MiguelPereira/travel-planner-multiagent/issues) and [milestones](https://github.com/1241187-MiguelPereira/travel-planner-multiagent/milestones) for current work.

## Local setup

Use uv **0.13.14** and Node.js **22.23.4**, which bundles npm **10.9.9**. uv
installs the Python **3.12.16** runtime pinned in `backend/.python-version`.
The backend uses FastAPI **0.168.0** and Uvicorn **0.56.0**. The frontend uses
React **19.3.1**, TypeScript **5.9.3** and Vite **8.4.2**.

Install dependencies from `backend/uv.lock` and `frontend/package-lock.json`.
Run these commands from the repository root.

```bash
(cd backend && uv sync --locked --managed-python)
(cd frontend && npm ci --no-audit --no-fund)
(cd frontend && npx --no-install playwright install --only-shell chromium)
```

Setup downloads public packages and the Chromium headless shell for the browser
smoke test. On Linux, add `--with-deps` to the Playwright install command if
system browser libraries are missing. The app and checks run without API keys
or travel or LLM services. The foundation has no environment variables to set.

## Local startup

From `backend/`, start FastAPI.

```bash
uv run --locked --offline uvicorn travel_planner.api.main:app --app-dir src --host 127.0.0.1 --port 8414 --workers 1
```

From `frontend/`, start Vite in another terminal.

```bash
npm run dev
```

Open [http://127.0.0.1:5414](http://127.0.0.1:5414) for the offline screen.
`GET /api/health` returns `{"status":"ok"}` on port 8414 or via Vite's
same-origin proxy on port 5414.

To serve the production build locally, run `npm run build` from `frontend/`
and then start or restart FastAPI with the same command. Open
[http://127.0.0.1:8414](http://127.0.0.1:8414) for the built screen.

## Local checks

From `backend/`:

```bash
uv run --locked --offline pytest -q
uv run --locked --offline ruff check .
uv run --locked --offline ruff format --check .
uv run --locked --offline mypy
```

From `frontend/`. Leave port 5414 free so Playwright can start its own server.

```bash
npm test
npm run lint
npm run format:check
npm run typecheck
npm run build
```

To apply formatting, run `uv run --locked --offline ruff format .` from
`backend/` or `npm run format` from `frontend/`. The GitHub Actions workflow
runs **Backend checks** and **Frontend checks** for pull requests targeting
`main` and pushes to `main`. Hosted job results appear on GitHub Actions.

The runtime and Playwright pins, loopback proxy, static serving, and in-process
ASGI test pattern come from
`spikes/spike-04-web/{uv.lock,package-lock.json,vite.config.ts,app.py,test_app.py}`
in laboratory commit `3f996f2da967cee54ee6e893f2180b20253f3268`.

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
