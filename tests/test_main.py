import pytest
from httpx import ASGITransport, AsyncClient
from backend.main import app


@pytest.fixture
def client():
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test")


@pytest.mark.asyncio
async def test_compile_empty_urls(client):
    r = await client.post("/api/compile", json={"urls": []})
    assert r.status_code == 400


@pytest.mark.asyncio
async def test_compile_invalid_url(client):
    r = await client.post("/api/compile", json={"urls": ["not-a-url"]})
    assert r.status_code == 200
    assert "html" in r.json()


@pytest.mark.asyncio
async def test_health(client):
    r = await client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
