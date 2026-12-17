from pathlib import Path
from typing import Literal

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

FRONTEND_BUILD = Path(__file__).resolve().parents[4] / "frontend" / "dist"


def create_app(frontend_build: Path = FRONTEND_BUILD) -> FastAPI:
    app = FastAPI(title="Travel Planner", docs_url=None, redoc_url=None)

    @app.get("/api/health")
    async def health() -> dict[str, Literal["ok"]]:
        return {"status": "ok"}

    if (frontend_build / "index.html").is_file():
        app.mount("/", StaticFiles(directory=frontend_build, html=True))

    return app


app = create_app()
