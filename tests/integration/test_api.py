"""Integration tests (requires running Docker services)."""
import pytest
from httpx import AsyncClient, ASGITransport

@pytest.fixture
async def client():
    from src.api.main import app
    async with app.router.lifespan_context(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            yield ac

@pytest.mark.asyncio
async def test_create_url(client):
    r = await client.post("/api/v1/shorten", json={"url": "https://example.com/test"})
    assert r.status_code == 201
    assert "short_code" in r.json()

@pytest.mark.asyncio
async def test_redirect(client):
    r1 = await client.post("/api/v1/shorten", json={"url": "https://google.com"})
    code = r1.json()["short_code"]
    r2 = await client.get(f"/{code}", follow_redirects=False)
    assert r2.status_code == 301

@pytest.mark.asyncio
async def test_not_found(client):
    r = await client.get("/nonexistent999", follow_redirects=False)
    assert r.status_code == 404

@pytest.mark.asyncio
async def test_custom_alias(client):
    r = await client.post("/api/v1/shorten", json={"url": "https://example.com", "custom_alias": "test-alias-unique"})
    assert r.status_code == 201
    assert r.json()["short_code"] == "test-alias-unique"

@pytest.mark.asyncio
async def test_duplicate_alias(client):
    await client.post("/api/v1/shorten", json={"url": "https://a.com", "custom_alias": "dup-test"})
    r = await client.post("/api/v1/shorten", json={"url": "https://b.com", "custom_alias": "dup-test"})
    assert r.status_code == 409

@pytest.mark.asyncio
async def test_analytics(client):
    r1 = await client.post("/api/v1/shorten", json={"url": "https://example.com"})
    code = r1.json()["short_code"]
    r2 = await client.get(f"/api/v1/analytics/{code}")
    assert r2.status_code == 200
    assert "total_clicks" in r2.json()
