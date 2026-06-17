import asyncio
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.database import get_db
from app.services.bible_aggregator import get_passage, search_passage
from app.services.bible_data import BOOKS, TRANSLATIONS, TRANSLATION_MAP

router = APIRouter(prefix="/passages", tags=["passages"])


@router.get("/books")
async def list_books():
    return BOOKS


@router.get("/translations")
async def list_translations():
    """Return all available translations grouped by language."""
    return TRANSLATIONS


@router.get("/translations/grouped")
async def list_translations_grouped():
    """Return translations organised by language_name for UI pickers."""
    groups: dict[str, list] = {}
    for t in TRANSLATIONS:
        lang = t.get("language_name", "Other")
        groups.setdefault(lang, []).append(t)
    return [{"language": lang, "translations": items} for lang, items in groups.items()]


def _resolve_translation(code: str) -> str:
    """Case-insensitive resolution — e.g. 'kjv' → 'KJV', 'darby' → 'Darby'."""
    if code in TRANSLATION_MAP:
        return code
    lower = code.lower()
    for key in TRANSLATION_MAP:
        if key.lower() == lower:
            return key
    return code  # pass-through; aggregator will raise ValueError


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
            data = await get_passage(book, chapter, t, db)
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
    db: AsyncSession = Depends(get_db),
):
    t = _resolve_translation(translation)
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
    db: AsyncSession = Depends(get_db),
):
    t = _resolve_translation(translation)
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
