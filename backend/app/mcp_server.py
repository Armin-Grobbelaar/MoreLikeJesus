"""
MoreLikeJesus MCP Server — exposes Bible reading, search, Verse of the Day,
and Greek/Hebrew-to-English interlinear translation tools to AI agents.

Transports:
  - Stdio:           python -m app.mcp_server
  - Streamable HTTP: mounted at /mcp on the FastAPI server (port 8100)
"""

from datetime import date
from typing import Optional

try:
    from mcp.server.mcpserver import MCPServer as FastMCP
except ImportError:
    from mcp.server.fastmcp import FastMCP
from sqlalchemy import select, text

from app.api.v1.interlinear import (
    _assemble_literal_en,
    _get_book_num,
    _translate_text_impl,
    _word_to_dict,
)
from app.api.v1.passages import VERSE_OF_THE_DAY_POOL, _resolve_translation
from app.models.database import AsyncSessionLocal, InterlinearWord
from app.services.bible_aggregator import get_passage, search_passage
from app.services.bible_data import BOOKS, TRANSLATIONS, TRANSLATION_MAP

mcp = FastMCP("MoreLikeJesus")


@mcp.tool()
async def list_books(testament: Optional[str] = None) -> list[dict]:
    """List canonical Bible books (optionally filter by testament: 'OT' or 'NT')."""
    if testament:
        t = testament.upper().strip()
        return [b for b in BOOKS if b["testament"] == t]
    return BOOKS


@mcp.tool()
async def list_translations(
    language: Optional[str] = None,
    available_only: bool = True,
) -> list[dict]:
    """List Bible translations with language and PostgreSQL availability info."""
    async with AsyncSessionLocal() as db:
        res = await db.execute(
            text("SELECT translation_code, COUNT(*) FROM bible_text GROUP BY translation_code")
        )
        counts = {r[0]: int(r[1]) for r in res.all()}

    items = []
    for t in TRANSLATIONS:
        if language and t["language"].lower() != language.lower():
            continue
        verse_count = counts.get(t["id"], 0)
        available = verse_count > 0
        if available_only and not available:
            continue
        items.append({**t, "available": available, "verse_count": verse_count})
    return items


@mcp.tool()
async def get_verse(
    book: str,
    chapter: int,
    verse: int,
    translation: str = "KJV",
    language: str = "en",
) -> dict:
    """Fetch a single Bible verse for a specified book, chapter, verse, language, and translation."""
    t = _resolve_translation(translation, language=language)
    async with AsyncSessionLocal() as db:
        result = await get_passage(book, chapter, t, db, verse=verse)
    meta = TRANSLATION_MAP.get(t, {})
    verses = result.get("verses", [])
    return {
        "reference": f"{book} {chapter}:{verse}",
        "book": book,
        "chapter": chapter,
        "verse": verse,
        "text": verses[0]["text"] if verses else "",
        "translation": t,
        "language": meta.get("language", language),
        "direction": meta.get("direction", "ltr"),
    }


@mcp.tool()
async def get_chapter(
    book: str,
    chapter: int,
    translation: str = "KJV",
    language: str = "en",
) -> dict:
    """Fetch a full Bible chapter for a specified book, chapter, language, and translation."""
    t = _resolve_translation(translation, language=language)
    async with AsyncSessionLocal() as db:
        result = await get_passage(book, chapter, t, db)
    meta = TRANSLATION_MAP.get(t, {})
    result["language"] = meta.get("language", language)
    result["direction"] = meta.get("direction", "ltr")
    return result


@mcp.tool()
async def get_verse_of_the_day(
    translation: str = "KJV",
    language: str = "en",
) -> dict:
    """Fetch today's deterministic Verse of the Day in the requested language and translation."""
    today = date.today()
    book, chapter, verse = VERSE_OF_THE_DAY_POOL[today.toordinal() % len(VERSE_OF_THE_DAY_POOL)]
    data = await get_verse(book, chapter, verse, translation=translation, language=language)
    data["date"] = today.isoformat()
    return data


@mcp.tool()
async def search_bible(
    query: str,
    translation: str = "KJV",
    limit: int = 20,
) -> dict:
    """Search for verses containing a keyword or phrase in a given translation."""
    t = _resolve_translation(translation)
    async with AsyncSessionLocal() as db:
        results = await search_passage(query, t, db)
    return {"query": query, "translation": t, "results": results[:limit]}


@mcp.tool()
async def get_interlinear_verse(book: str, chapter: int, verse: int) -> dict:
    """Fetch word-by-word Hebrew/Greek interlinear data and literal English translation for a verse."""
    book_num = _get_book_num(book)
    async with AsyncSessionLocal() as db:
        stmt = (
            select(InterlinearWord)
            .where(
                InterlinearWord.book_number == book_num,
                InterlinearWord.chapter == chapter,
                InterlinearWord.verse == verse,
            )
            .order_by(InterlinearWord.word_num)
        )
        res = await db.execute(stmt)
        words = res.scalars().all()
    word_dicts = [_word_to_dict(w) for w in words]
    return {
        "book": book,
        "chapter": chapter,
        "verse": verse,
        "literal_en": _assemble_literal_en(word_dicts),
        "words": word_dicts,
    }


@mcp.tool()
async def translate_greek_hebrew(text_input: str) -> dict:
    """Translate Greek, Hebrew, or Strong's numbers (e.g. 'H7225 H1254 H430') word-by-word into English."""
    async with AsyncSessionLocal() as db:
        return await _translate_text_impl(text_input, db)


@mcp.tool()
async def lookup_strongs(code: str) -> dict:
    """Look up occurrences and English glosses for a Strong's number (e.g. H430 or G3056)."""
    norm = code.upper().strip()
    async with AsyncSessionLocal() as db:
        stmt = (
            select(InterlinearWord)
            .where(InterlinearWord.strongs == norm)
            .order_by(InterlinearWord.book_number, InterlinearWord.chapter, InterlinearWord.verse)
            .limit(50)
        )
        res = await db.execute(stmt)
        words = res.scalars().all()
    return {
        "strongs": norm,
        "count": len(words),
        "occurrences": [_word_to_dict(w) for w in words],
    }


if __name__ == "__main__":
    mcp.run()
