from pathlib import Path

import httpx
import pytest

from travel_planner.api.main import create_app

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


async def test_health_without_frontend_build(tmp_path: Path) -> None:
    transport = httpx.ASGITransport(app=create_app(tmp_path / "dist"))
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_serves_built_frontend_alongside_health(tmp_path: Path) -> None:
    index = "<!doctype html><title>Offline foundation</title>"
    (tmp_path / "index.html").write_text(index, encoding="utf-8")

    transport = httpx.ASGITransport(app=create_app(tmp_path))
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/")
        health = await client.get("/api/health")

    assert response.status_code == 200
    assert response.text == index
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}
