"""Smoke tests for the MoreLikeJesus Bible backend API.

Sync tests only — no async framework needed. The static endpoints
(books, translations, health) are exercised via httpx's sync client.
"""
import httpx
from fastapi.testclient import TestClient


def _get_client():
    """Import app inside the function to avoid module-level DB engine init."""
    from app.main import app
    return TestClient(app)


def test_health_endpoint():
    """Health endpoint returns 200 and correct JSON."""
    client = _get_client()
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "morelikejesus-backend"


def test_books_endpoint_returns_all_66():
    """Books endpoint returns the canonical 66-book list."""
    client = _get_client()
    response = client.get("/api/v1/passages/books")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 66
    assert data[0]["name"] == "Genesis"
    assert data[65]["name"] == "Revelation"


def test_books_have_required_fields():
    """Each book entry has required metadata fields."""
    client = _get_client()
    response = client.get("/api/v1/passages/books")
    data = response.json()
    for book in data:
        assert "id" in book
        assert "name" in book
        assert "testament" in book
        assert "chapters" in book
        assert book["testament"] in ("OT", "NT")


def test_translations_endpoint():
    """Translations endpoint returns list with required fields."""
    client = _get_client()
    response = client.get("/api/v1/passages/translations")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    for t in data:
        assert "id" in t
        assert "name" in t


def test_ot_books_count():
    """Old Testament has exactly 39 books."""
    client = _get_client()
    data = client.get("/api/v1/passages/books").json()
    ot = [b for b in data if b["testament"] == "OT"]
    assert len(ot) == 39


def test_nt_books_count():
    """New Testament has exactly 27 books."""
    client = _get_client()
    data = client.get("/api/v1/passages/books").json()
    nt = [b for b in data if b["testament"] == "NT"]
    assert len(nt) == 27


def test_info_includes_mcp():
    """Info endpoint advertises MCP endpoint and counts."""
    client = _get_client()
    res = client.get("/api/v1/info")
    assert res.status_code == 200
    data = res.json()
    assert data["books_count"] == 66
    assert data["mcp_endpoint"] == "/mcp"


def test_verse_of_the_day_with_mock_db():
    """GET /api/v1/passages/verse-of-the-day returns structured daily verse."""
    from unittest.mock import AsyncMock, MagicMock
    from app.main import app
    from app.models.database import get_db

    mock_row = MagicMock()
    mock_row.verse = 16
    mock_row.text = "For God so loved the world..."

    mock_res = MagicMock()
    mock_res.all.return_value = [mock_row]

    mock_db = AsyncMock()
    mock_db.execute.return_value = mock_res

    async def override_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_db
    try:
        client = _get_client()
        res = client.get("/api/v1/passages/verse-of-the-day?translation=KJV&language=en&for_date=2026-12-27")
        assert res.status_code == 200
        body = res.json()
        assert body["date"] == "2026-12-27"
        assert body["translation"] == "KJV"
        assert body["language"] == "en"
        assert body["text"] == "For God so loved the world..."
    finally:
        app.dependency_overrides.clear()
