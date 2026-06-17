"""
Interlinear Bible API — word-for-word Hebrew/Greek with multilingual glosses.

Data: STEPBible-Data CC BY 4.0 — attribution: STEPBible.org / Tyndale House Cambridge
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.models.database import InterlinearWord, get_db
from app.services.bible_data import BOOKS

router = APIRouter(prefix="/interlinear", tags=["interlinear"])

_BOOK_NUM: dict[str, int] = {}
for b in BOOKS:
    _BOOK_NUM[b["name"].lower()] = b["id"]
    _BOOK_NUM[b["abbrev"].lower()] = b["id"]
_BOOK_NUM_TO_NAME = {b["id"]: b["name"] for b in BOOKS}
_BOOK_NUM_TO_TEST = {b["id"]: "NT" if b["testament"] == "NT" else "OT" for b in BOOKS}


def _word_to_dict(w: InterlinearWord) -> dict:
    return {
        "id":           w.id,
        "testament":    w.testament,
        "book_number":  w.book_number,
        "chapter":      w.chapter,
        "verse":        w.verse,
        "word_num":     w.word_num,
        "original":     w.original,
        "translit":     w.translit,
        "strongs":      w.strongs,
        "grammar_code": w.grammar_code,
        "grammar_en":   w.grammar_en,
        "gloss_en":     w.gloss_en,
        "gloss_af":     w.gloss_af,
        "gloss_de":     w.gloss_de,
        "gloss_fr":     w.gloss_fr,
        "gloss_nl":     w.gloss_nl,
        "lemma":        w.lemma,
        "direction":    "rtl" if w.testament == "OT" else "ltr",
    }


def _get_book_num(book: str) -> int:
    n = book.lower().strip()
    num = _BOOK_NUM.get(n)
    if num is None:
        raise HTTPException(status_code=404, detail=f"Unknown book: {book!r}")
    return num


@router.get("/availability")
async def check_availability(db: AsyncSession = Depends(get_db)):
    """Check how many interlinear words are seeded."""
    result = await db.execute(
        text("SELECT COUNT(*) FROM interlinear_word WHERE testament = 'OT'")
    )
    ot = result.scalar() or 0
    result = await db.execute(
        text("SELECT COUNT(*) FROM interlinear_word WHERE testament = 'NT'")
    )
    nt = result.scalar() or 0
    return {
        "seeded": (ot + nt) > 1000,
        "hebrew_ot_words": ot,
        "greek_nt_words": nt,
        "total_words": ot + nt,
        "attribution": "STEPBible.org / Tyndale House Cambridge — CC BY 4.0",
    }


@router.get("/{book}/{chapter}/{verse}")
async def get_verse(
    book: str,
    chapter: int,
    verse: int,
    lang: Optional[str] = Query(default=None, description="Filter gloss language: af, de, fr, nl"),
    db: AsyncSession = Depends(get_db),
):
    """
    Return all words for a single verse with multilingual glosses.
    Hebrew OT returns words right-to-left. Greek NT left-to-right.
    """
    book_num = _get_book_num(book)
    stmt = (
        select(InterlinearWord)
        .where(
            InterlinearWord.book_number == book_num,
            InterlinearWord.chapter == chapter,
            InterlinearWord.verse == verse,
        )
        .order_by(InterlinearWord.word_num)
    )
    result = await db.execute(stmt)
    words = result.scalars().all()

    if not words:
        testament = _BOOK_NUM_TO_TEST.get(book_num, "OT")
        raise HTTPException(
            status_code=404,
            detail=(
                f"No interlinear data for {book} {chapter}:{verse}. "
                f"Run: docker exec bible-backend python -m app.scripts.seed_interlinear"
            ),
        )

    testament = words[0].testament if words else "OT"
    book_name = _BOOK_NUM_TO_NAME.get(book_num, book)
    return {
        "book":      book_name,
        "chapter":   chapter,
        "verse":     verse,
        "testament": testament,
        "direction": "rtl" if testament == "OT" else "ltr",
        "script":    "Hebrew" if testament == "OT" else "Greek",
        "attribution": "STEPBible.org / Tyndale House Cambridge — CC BY 4.0",
        "words": [_word_to_dict(w) for w in words],
    }


@router.get("/{book}/{chapter}")
async def get_chapter(
    book: str,
    chapter: int,
    db: AsyncSession = Depends(get_db),
):
    """
    Return all words for a chapter, grouped by verse.
    """
    book_num = _get_book_num(book)
    stmt = (
        select(InterlinearWord)
        .where(
            InterlinearWord.book_number == book_num,
            InterlinearWord.chapter == chapter,
        )
        .order_by(InterlinearWord.verse, InterlinearWord.word_num)
    )
    result = await db.execute(stmt)
    words = result.scalars().all()

    if not words:
        raise HTTPException(
            status_code=404,
            detail=(
                f"No interlinear data for {book} {chapter}. "
                "Run: docker exec bible-backend python -m app.scripts.seed_interlinear"
            ),
        )

    # Group by verse
    by_verse: dict[int, list] = {}
    for w in words:
        by_verse.setdefault(w.verse, []).append(_word_to_dict(w))

    testament = words[0].testament if words else "OT"
    book_name = _BOOK_NUM_TO_NAME.get(book_num, book)

    return {
        "book":      book_name,
        "chapter":   chapter,
        "testament": testament,
        "direction": "rtl" if testament == "OT" else "ltr",
        "script":    "Hebrew" if testament == "OT" else "Greek",
        "attribution": "STEPBible.org / Tyndale House Cambridge — CC BY 4.0",
        "verses": [
            {"verse": v, "words": ws}
            for v, ws in sorted(by_verse.items())
        ],
    }


@router.get("/strongs/{code}")
async def get_strongs(code: str, db: AsyncSession = Depends(get_db)):
    """
    Return all occurrences of a Strong's number across the Bible.
    """
    code = code.upper().strip()
    stmt = (
        select(InterlinearWord)
        .where(InterlinearWord.strongs == code)
        .order_by(InterlinearWord.book_number, InterlinearWord.chapter, InterlinearWord.verse)
        .limit(200)
    )
    result = await db.execute(stmt)
    words = result.scalars().all()

    if not words:
        raise HTTPException(status_code=404, detail=f"No occurrences found for {code}")

    return {
        "strongs":     code,
        "count":       len(words),
        "attribution": "STEPBible.org / Tyndale House Cambridge — CC BY 4.0",
        "occurrences": [_word_to_dict(w) for w in words],
    }
