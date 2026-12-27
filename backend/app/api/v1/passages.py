import asyncio
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.database import AsyncSessionLocal, get_db
from app.services.bible_aggregator import get_passage, search_passage
from app.services.bible_data import BOOKS, TRANSLATIONS, TRANSLATION_MAP

router = APIRouter(prefix="/passages", tags=["passages"])

# Curated daily verses (book, chapter, verse) for deterministic Verse of the Day
VERSE_OF_THE_DAY_POOL: list[tuple[str, int, int]] = [
    ("John", 3, 16),
    ("Psalms", 23, 1),
    ("Proverbs", 3, 5),
    ("Philippians", 4, 13),
    ("Romans", 8, 28),
    ("Isaiah", 40, 31),
    ("Jeremiah", 29, 11),
    ("Matthew", 11, 28),
    ("Joshua", 1, 9),
    ("Psalms", 46, 1),
    ("Romans", 12, 2),
    ("Galatians", 5, 22),
    ("Ephesians", 2, 8),
    ("Colossians", 3, 23),
    ("2 Timothy", 1, 7),
    ("Hebrews", 11, 1),
    ("James", 1, 5),
    ("1 Peter", 5, 7),
    ("1 John", 4, 19),
    ("Psalms", 119, 105),
    ("Matthew", 5, 16),
    ("Matthew", 6, 33),
    ("John", 14, 6),
    ("Romans", 5, 8),
    ("1 Corinthians", 13, 4),
    ("2 Corinthians", 5, 17),
    ("Micah", 6, 8),
    ("Psalms", 27, 1),
    ("Proverbs", 16, 3),
    ("Isaiah", 41, 10),
    ("Lamentations", 3, 22),
]


@router.get("/books")
async def list_books():
    return BOOKS


async def _seeded_counts(db: AsyncSession) -> dict[str, int]:
    try:
        res = await db.execute(
            text("SELECT translation_code, COUNT(*) AS n FROM bible_text GROUP BY translation_code")
        )
        return {r[0]: int(r[1]) for r in res.all()}
    except Exception:
        return {}


@router.get("/translations")
async def list_translations(
    language: Optional[str] = Query(default=None, description="Filter by ISO language code, e.g. en, de, fr, he, grc"),
    available_only: bool = Query(default=False, description="Only return translations seeded in PostgreSQL"),
    db: AsyncSession = Depends(get_db),
):
    """Return all available translations with PostgreSQL availability metadata."""
    counts = await _seeded_counts(db)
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


@router.get("/translations/grouped")
async def list_translations_grouped(
    available_only: bool = Query(default=False),
    db: AsyncSession = Depends(get_db),
):
    """Return translations organised by language_name for UI pickers."""
    counts = await _seeded_counts(db)
    groups: dict[str, list] = {}
    for t in TRANSLATIONS:
        verse_count = counts.get(t["id"], 0)
        available = verse_count > 0
        if available_only and not available:
            continue
        lang = t.get("language_name", "Other")
        groups.setdefault(lang, []).append({**t, "available": available, "verse_count": verse_count})
    return [{"language": lang, "translations": items} for lang, items in groups.items()]


def _resolve_translation(code: str, language: Optional[str] = None) -> str:
    """Case-insensitive resolution — e.g. 'kjv' → 'KJV', optionally validating language."""
    resolved = code
    if code not in TRANSLATION_MAP:
        lower = code.lower()
        for key in TRANSLATION_MAP:
            if key.lower() == lower:
                resolved = key
                break

    if language:
        meta = TRANSLATION_MAP.get(resolved)
        if meta and meta.get("language", "").lower() != language.lower():
            # If user requested a language that doesn't match the code, try finding default for that language
            for t in TRANSLATIONS:
                if t["language"].lower() == language.lower():
                    raise HTTPException(
                        status_code=400,
                        detail=f"Translation {resolved!r} is language {meta.get('language')!r}, not {language!r}.",
                    )
    return resolved


@router.get("/verse-of-the-day")
async def verse_of_the_day(
    translation: str = Query(default="KJV", description="Translation code, e.g. KJV, BSB, ASV"),
    language: str = Query(default="en", description="ISO language code, e.g. en, de, fr, nl"),
    for_date: Optional[str] = Query(default=None, description="Optional YYYY-MM-DD date"),
    db: AsyncSession = Depends(get_db),
):
    """Integration endpoint: deterministic Verse of the Day for external apps & widgets."""
    try:
        target_date = date.fromisoformat(for_date) if for_date else date.today()
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid for_date; expected YYYY-MM-DD.")

    idx = target_date.toordinal() % len(VERSE_OF_THE_DAY_POOL)
    book, chapter, verse = VERSE_OF_THE_DAY_POOL[idx]
    t = _resolve_translation(translation, language=language)

    try:
        result = await get_passage(book, chapter, t, db, verse=verse)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

    meta = TRANSLATION_MAP.get(t, {})
    verses = result.get("verses", [])
    verse_text = verses[0]["text"] if verses else ""
    return {
        "date": target_date.isoformat(),
        "reference": f"{book} {chapter}:{verse}",
        "book": book,
        "chapter": chapter,
        "verse": verse,
        "text": verse_text,
        "translation": t,
        "language": meta.get("language", language),
        "language_name": meta.get("language_name", ""),
        "direction": meta.get("direction", "ltr"),
    }


@router.get("/verse")
async def get_verse_query(
    book: str = Query(..., description="Book name or abbreviation, e.g. John, Gen"),
    chapter: int = Query(..., ge=1, description="Chapter number"),
    verse: int = Query(..., ge=1, description="Verse number"),
    language: str = Query(..., description="ISO language code, e.g. en, de, fr, nl, he, grc"),
    translation: str = Query(..., description="Translation code, e.g. KJV, BSB, GerElb1871"),
    db: AsyncSession = Depends(get_db),
):
    """Integration endpoint: fetch a single verse with explicit language and translation."""
    t = _resolve_translation(translation, language=language)
    try:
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
            "language_name": meta.get("language_name", ""),
            "direction": meta.get("direction", "ltr"),
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@router.get("/chapter")
async def get_chapter_query(
    book: str = Query(..., description="Book name or abbreviation, e.g. Genesis, John"),
    chapter: int = Query(..., ge=1, description="Chapter number"),
    language: str = Query(..., description="ISO language code, e.g. en, de, fr, nl, he, grc"),
    translation: str = Query(..., description="Translation code, e.g. KJV, BSB, GerElb1871"),
    db: AsyncSession = Depends(get_db),
):
    """Integration endpoint: fetch a full chapter with explicit language and translation."""
    t = _resolve_translation(translation, language=language)
    try:
        result = await get_passage(book, chapter, t, db)
        meta = TRANSLATION_MAP.get(t, {})
        result["language"] = meta.get("language", language)
        result["language_name"] = meta.get("language_name", "")
        result["direction"] = meta.get("direction", "ltr")
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@router.get("/search")
async def search(
    q: str = Query(min_length=2),
    translation: str = Query(default="KJV"),
    db: AsyncSession = Depends(get_db),
):
    t = _resolve_translation(translation)
    results = await search_passage(q, t, db)
    return {"query": q, "translation": t, "results": results}


@router.get("/parallel/{book}/{chapter}")
async def get_parallel(
    book: str,
    chapter: int,
    translations: str = Query(description="Comma-separated, e.g. KJV,HebModern,Byz"),
    db: AsyncSession = Depends(get_db),
):
    translation_list = [_resolve_translation(t.strip()) for t in translations.split(",") if t.strip()]
    if not translation_list:
        raise HTTPException(status_code=400, detail="Provide at least one translation")
    if len(translation_list) > 4:
        raise HTTPException(status_code=400, detail="Max 4 translations in parallel view")

    async def fetch(t: str):
        try:
            async with AsyncSessionLocal() as session:
                data = await get_passage(book, chapter, t, session)
            data["translation"] = t
            meta = TRANSLATION_MAP.get(t, {})
            data["direction"] = meta.get("direction", "ltr")
            data["language_name"] = meta.get("language_name", "")
            return data
        except Exception as e:
            return {"translation": t, "error": str(e), "verses": [], "direction": "ltr"}

    results = await asyncio.gather(*[fetch(t) for t in translation_list])
    return {"book": book, "chapter": chapter, "translations": list(results)}


@router.get("/{book}/{chapter}/{verse}")
async def get_verse(
    book: str,
    chapter: int,
    verse: int,
    translation: str = Query(default="KJV"),
    language: Optional[str] = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    t = _resolve_translation(translation, language=language)
    try:
        result = await get_passage(book, chapter, t, db, verse=verse)
        meta = TRANSLATION_MAP.get(t, {})
        result["direction"] = meta.get("direction", "ltr")
        result["language_name"] = meta.get("language_name", "")
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@router.get("/{book}/{chapter}")
async def get_chapter(
    book: str,
    chapter: int,
    translation: str = Query(default="KJV"),
    language: Optional[str] = Query(default=None),
    db: AsyncSession = Depends(get_db),
):
    t = _resolve_translation(translation, language=language)
    try:
        result = await get_passage(book, chapter, t, db)
        meta = TRANSLATION_MAP.get(t, {})
        result["direction"] = meta.get("direction", "ltr")
        result["language_name"] = meta.get("language_name", "")
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
