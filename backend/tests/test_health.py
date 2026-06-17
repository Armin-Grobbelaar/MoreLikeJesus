"""Smoke tests for the Verbum Bible backend API.

These tests use ASGI transport so no real DB connection is needed for
endpoint-structure tests (health, books, translations).
"""
import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import patch, AsyncMock


@pytest.fixture(autouse=True)
def mock_db_engine(monkeypatch):
    """Prevent real DB connections during unit tests."""
    monkeypatch.setattr(
        "app.models.database.create_tables",
        AsyncMock(return_value=None),
    )


@pytest.mark.asyncio
async def test_health_endpoint():
    """Health endpoint returns 200 and correct JSON."""
    from app.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "service" in data


@pytest.mark.asyncio
async def test_books_endpoint_returns_all_66():
    """Books endpoint returns the canonical 66-book list."""
    from app.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/books")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 66
    # Spot-check first and last
    assert data[0]["name"] == "Genesis"
    assert data[65]["name"] == "Revelation"


@pytest.mark.asyncio
async def test_books_have_required_fields():
    """Each book entry has required metadata fields."""
    from app.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/books")
    data = response.json()
    for book in data:
        assert "id" in book
        assert "name" in book
        assert "testament" in book
        assert "chapters" in book
        assert book["testament"] in ("OT", "NT")


@pytest.mark.asyncio
async def test_translations_endpoint():
    """Translations endpoint returns list with required fields."""
    from app.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/translations")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    for t in data:
        assert "id" in t
        assert "name" in t
        assert "language" in t


@pytest.mark.asyncio
async def test_ot_books_count():
    """Old Testament should have exactly 39 books."""
    from app.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/books")
    data = response.json()
    ot = [b for b in data if b["testament"] == "OT"]
    assert len(ot) == 39


@pytest.mark.asyncio
async def test_nt_books_count():
    """New Testament should have exactly 27 books."""
    from app.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/books")
    data = response.json()
    nt = [b for b in data if b["testament"] == "NT"]
    assert len(nt) == 27
