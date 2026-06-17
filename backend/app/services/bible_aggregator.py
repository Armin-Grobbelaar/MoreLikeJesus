"""
Bible Aggregator — routes passage requests to the correct source:

Priority order:
  1. local-db  → PostgreSQL bible_text table (seeded on startup, 100% offline)
  2. selfhosted → samhaswon/selfhosted-bible container (port 5010)
  3. go-api    → rkeplin/bible-go-api container (port 8084)
  4. esv-api   → Crossway ESV API (online, with local cache)
"""

import logging
from typing import Optional

import httpx
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.database import BibleText
from app.services.bible_data import (
    BOOKS, BOOK_NAME_MAP, TRANSLATION_MAP,
    get_book_by_name, is_local_db, is_rtl
)
from app.services.esv_client import get_esv_passage

settings = get_settings()
log = logging.getLogger(__name__)

# ── Book name → number map (1-indexed, matches scrollmapper) ─────────────────
_BOOK_NUM: dict[str, int] = {b["name"].lower(): b["id"] for b in BOOKS}
_BOOK_NUM.update({b["abbrev"].lower(): b["id"] for b in BOOKS})


def _book_number(book_name: str) -> int:
    n = book_name.lower().strip()
    num = _BOOK_NUM.get(n)
    if num is None:
        raise ValueError(f"Unknown book: {book_name!r}")
    return num


# ── Local PostgreSQL queries ──────────────────────────────────────────────────

async def _get_from_local_db(
    book: str, chapter: int, translation: str, db: AsyncSession, verse: Optional[int] = None
) -> dict:
    book_num = _book_number(book)
    query = (
        select(BibleText.verse, BibleText.text)
        .where(
            BibleText.translation_code == translation,
            BibleText.book_number == book_num,
            BibleText.chapter == chapter,
        )
    )
    if verse is not None:
        query = query.where(BibleText.verse == verse)
    query = query.order_by(BibleText.verse)

    result = await db.execute(query)
    rows = result.all()

    if not rows:
        raise ValueError(
            f"{translation} text not found for {book} {chapter}"
            + (f":{verse}" if verse else "")
            + ". The translation may not be seeded yet."
        )

    verses = [{"verse": r.verse, "text": r.text} for r in rows]
    meta = TRANSLATION_MAP.get(translation, {})
    return {
        "book": book,
        "chapter": chapter,
        "translation": translation,
        "direction": meta.get("direction", "ltr"),
        "language": meta.get("language", "en"),
        "verses": verses,
    }


async def _search_local_db(
    query: str, translation: str, db: AsyncSession, limit: int = 50
) -> list[dict]:
    """Full-text search across the local bible_text table."""
    book_num_from_name = {b["name"]: b["id"] for b in BOOKS}
    book_num_to_name   = {b["id"]: b["name"] for b in BOOKS}

    stmt = text("""
        SELECT translation_code, book_number, chapter, verse, text
        FROM bible_text
        WHERE translation_code = :code
          AND text ILIKE :pattern
        ORDER BY book_number, chapter, verse
        LIMIT :lim
    """)
    result = await db.execute(
        stmt,
        {"code": translation, "pattern": f"%{query}%", "lim": limit}
    )
    rows = result.all()
    return [
        {
            "translation": r.translation_code,
            "book": book_num_to_name.get(r.book_number, str(r.book_number)),
            "chapter": r.chapter,
            "verse": r.verse,
            "text": r.text,
        }
        for r in rows
    ]


# ── External API helpers ──────────────────────────────────────────────────────

async def _get_from_selfhosted(book: str, chapter: int, translation: str) -> dict:
    url = f"{settings.SELFHOSTED_BIBLE_URL}/api/{translation}/{book}/{chapter}"
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        data = resp.json()
    # selfhosted returns list of {verse, text} or similar
    verses = []
    if isinstance(data, list):
        for item in data:
            verses.append({"verse": item.get("verse", 0), "text": item.get("text", "")})
    elif isinstance(data, dict):
        verses = data.get("verses", [])
    return {"book": book, "chapter": chapter, "translation": translation, "direction": "ltr", "verses": verses}


async def _get_from_go_api(book: str, chapter: int, translation: str, verse: Optional[int] = None) -> dict:
    book_data = get_book_by_name(book)
    if not book_data:
        raise ValueError(f"Unknown book: {book}")
    book_id = book_data["id"]
    url = f"{settings.BIBLE_GO_API_URL}/api/{translation}/{book_id}/{chapter}"
    if verse:
        url += f"/{verse}"
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        data = resp.json()
    verses = []
    if isinstance(data, list):
        for item in data:
            verses.append({"verse": item.get("verse", 0), "text": item.get("text", "")})
    elif isinstance(data, dict):
        verses = data.get("verses", data.get("data", []))
    return {"book": book, "chapter": chapter, "translation": translation, "direction": "ltr", "verses": verses}


# ── Public interface ──────────────────────────────────────────────────────────

async def get_passage(
    book: str, chapter: int, translation: str, db: AsyncSession, verse: Optional[int] = None
) -> dict:
    """Fetch a passage, routing to the correct backend."""
    t = translation.strip()
    meta = TRANSLATION_MAP.get(t)

    if meta is None:
        raise ValueError(f"Unknown translation: {t!r}")

    source = meta["source"]

    if source == "local-db":
        return await _get_from_local_db(book, chapter, t, db, verse)

    if source == "selfhosted":
        try:
            return await _get_from_selfhosted(book, chapter, t)
        except Exception as e:
            log.warning("selfhosted failed for %s, trying local-db: %s", t, e)
            return await _get_from_local_db(book, chapter, t, db, verse)

    if source == "go-api":
        try:
            return await _get_from_go_api(book, chapter, t, verse)
        except Exception as e:
            log.warning("go-api failed for %s, trying local-db: %s", t, e)
            return await _get_from_local_db(book, chapter, t, db, verse)

    if source == "esv-api":
        ref = f"{book} {chapter}" + (f":{verse}" if verse else "")
        return await get_esv_passage(ref, db)

    raise ValueError(f"Unknown source {source!r} for translation {t!r}")


async def search_passage(q: str, translation: str, db: AsyncSession) -> list[dict]:
    """Search for verses matching a query string."""
    meta = TRANSLATION_MAP.get(translation)
    if meta is None:
        return []

    source = meta["source"]

    if source in ("local-db", "selfhosted", "go-api"):
        # Always try local DB first for search
        results = await _search_local_db(q, translation, db)
        if results:
            return results

    # Fallback: no results
    return []
