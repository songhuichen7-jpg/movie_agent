# tests/test_chat_api.py
import pytest
from httpx import AsyncClient, ASGITransport


@pytest.mark.asyncio
async def test_health_endpoint(monkeypatch):
    # Set required env vars so Settings can be constructed
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    monkeypatch.setenv("TMDB_API_KEY", "test")

    from backend.main import create_app
    app = create_app()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] in ("ok", "degraded")
        assert "checks" in data
