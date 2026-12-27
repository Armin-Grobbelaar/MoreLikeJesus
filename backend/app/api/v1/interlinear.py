"""
Interlinear Bible API — word-for-word Hebrew/Greek with multilingual glosses.

Data: STEPBible-Data CC BY 4.0 — attribution: STEPBible.org / Tyndale House Cambridge
"""
import re
import unicodedata
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func, literal_column, or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.models.database import InterlinearWord, get_db
from app.scripts.interlinear_glosses import get_glosses
from app.services.bible_data import BOOKS

router = APIRouter(prefix="/interlinear", tags=["interlinear"])

_BOOK_NUM: dict[str, int] = {}
for b in BOOKS:
    _BOOK_NUM[b["name"].lower()] = b["id"]
    _BOOK_NUM[b["abbrev"].lower()] = b["id"]
_BOOK_NUM_TO_NAME = {b["id"]: b["name"] for b in BOOKS}
_BOOK_NUM_TO_TEST = {b["id"]: "NT" if b["testament"] == "NT" else "OT" for b in BOOKS}


_TAGNT_STRONGS_RE = re.compile(r"^([GH]\d+[A-Za-z]?)=(.+)$")
_TAGNT_ORIG_RE = re.compile(r"^(.+?)\s*\(([^)]+)\)$")


def _word_to_dict(w: InterlinearWord) -> dict:
    original = w.original
    translit = w.translit
    strongs = w.strongs
    grammar_code = w.grammar_code
    grammar_en = w.grammar_en
    gloss_en = w.gloss_en
    lemma = w.lemma

    # Normalize TAGNT rows where col3=gloss_en, col4=lemma=gloss, col5=Strongs=Morph
    if gloss_en:
        m_sg = _TAGNT_STRONGS_RE.match(gloss_en.strip())
        if m_sg:
            real_strongs = m_sg.group(1)
            real_morph = m_sg.group(2)
            real_gloss = translit
            real_translit = None
            m_orig = _TAGNT_ORIG_RE.match(original or "")
            if m_orig:
                original = m_orig.group(1).strip()
                real_translit = m_orig.group(2).strip()
            if strongs and "=" in strongs:
                lemma = strongs.split("=", 1)[0].strip()
            strongs = real_strongs
            grammar_code = real_morph
            gloss_en = real_gloss
            translit = real_translit

    return {
        "id":           w.id,
        "testament":    w.testament,
        "book_number":  w.book_number,
        "chapter":      w.chapter,
        "verse":        w.verse,
        "word_num":     w.word_num,
        "original":     original,
        "translit":     translit,
        "strongs":      strongs,
        "grammar_code": grammar_code,
        "grammar_en":   grammar_en,
        "gloss_en":     gloss_en,
        "gloss_af":     w.gloss_af,
        "gloss_de":     w.gloss_de,
        "gloss_fr":     w.gloss_fr,
        "gloss_nl":     w.gloss_nl,
        "lemma":        lemma,
        "direction":    "rtl" if w.testament == "OT" else "ltr",
    }


def _assemble_literal_en(words: list) -> str:
    """Assemble a readable word-for-word English literal translation from gloss_en tokens."""
    parts: list[str] = []
    for w in words:
        gloss = w.get("gloss_en") if isinstance(w, dict) else getattr(w, "gloss_en", None)
        if not gloss:
            continue
        cleaned = gloss.strip()
        if not cleaned or cleaned in {"~", "-", "—"}:
            continue
        parts.append(cleaned)
    return " ".join(parts)


def _strip_marks(s: str) -> str:
    """Remove combining diacritics/niqqud/accents for fuzzy Greek/Hebrew matching."""
    nfd = unicodedata.normalize("NFD", s)
    return "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")


_STRONGS_RE = re.compile(r"^[HhGg]\d+[A-Za-z]?$")
_PUNCT_RE = re.compile(r"^[\s.,;:··׃־()\[\]\"'«»]+|[\s.,;:··׃־()\[\]\"'«»]+$")


class TranslateRequest(BaseModel):
    text: str


async def _translate_text_impl(raw_text: str, db: AsyncSession) -> dict:
    tokens_raw = [t for t in raw_text.strip().split() if t.strip()]
    if not tokens_raw:
        raise HTTPException(status_code=400, detail="Provide Greek, Hebrew, or Strong's text to translate.")

    translated: list[dict] = []
    for raw_tok in tokens_raw[:100]:
        tok = _PUNCT_RE.sub("", raw_tok)
        if not tok:
            continue

        match_word: Optional[InterlinearWord] = None
        if _STRONGS_RE.match(tok):
            code = tok.upper()
            stmt = (
                select(InterlinearWord)
                .where(or_(InterlinearWord.strongs == code, InterlinearWord.gloss_en.like(f"{code}=%")))
                .limit(1)
            )
            res = await db.execute(stmt)
            match_word = res.scalars().first()
            if not match_word and code[-1].isalpha():
                base = code[:-1]
                stmt = (
                    select(InterlinearWord)
                    .where(or_(InterlinearWord.strongs == base, InterlinearWord.gloss_en.like(f"{base}=%")))
                    .limit(1)
                )
                res = await db.execute(stmt)
                match_word = res.scalars().first()
            if match_word:
                d = _word_to_dict(match_word)
                d["input"] = raw_tok
                translated.append(d)
            else:
                multi = get_glosses(code)
                translated.append({
                    "input": raw_tok,
                    "original": code,
                    "translit": None,
                    "strongs": code,
                    "grammar_code": None,
                    "grammar_en": None,
                    "gloss_en": None,
                    "gloss_af": multi.get("af"),
                    "gloss_de": multi.get("de"),
                    "gloss_fr": multi.get("fr"),
                    "gloss_nl": multi.get("nl"),
                    "direction": "rtl" if code.startswith("H") else "ltr",
                })
            continue

        # Exact match on original Greek/Hebrew word
        stmt = select(InterlinearWord).where(InterlinearWord.original == tok).limit(1)
        res = await db.execute(stmt)
        match_word = res.scalars().first()

        # Fuzzy match stripping Hebrew/Greek diacritics & TAGNT parenthetical translit
        if not match_word:
            stripped = _strip_marks(tok).lower()
            if stripped:
                try:
                    norm_col = func.lower(
                        func.regexp_replace(
                            func.normalize(
                                func.split_part(InterlinearWord.original, " ", 1),
                                literal_column("NFD"),
                            ),
                            r"[\u0591-\u05C7\u0300-\u036F.,;:··׃־()\[\]]",
                            "",
                            "g",
                        )
                    )
                    stmt = select(InterlinearWord).where(norm_col == stripped).limit(1)
                    res = await db.execute(stmt)
                    match_word = res.scalars().first()
                except Exception:
                    await db.rollback()
                    match_word = None

        if match_word:
            d = _word_to_dict(match_word)
            d["input"] = raw_tok
            translated.append(d)
        else:
            translated.append({
                "input": raw_tok,
                "original": tok,
                "translit": None,
                "strongs": None,
                "grammar_code": None,
                "grammar_en": None,
                "gloss_en": None,
                "gloss_af": None,
                "gloss_de": None,
                "gloss_fr": None,
                "gloss_nl": None,
                "direction": "rtl" if any("\u0590" <= c <= "\u05FF" for c in tok) else "ltr",
            })

    return {
        "input": raw_text,
        "count": len(translated),
        "literal_en": _assemble_literal_en(translated),
        "attribution": "STEPBible.org / Tyndale House Cambridge — CC BY 4.0",
        "tokens": translated,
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


@router.post("/translate")
async def translate_post(
    payload: TranslateRequest,
    db: AsyncSession = Depends(get_db),
):
    """Translate Greek, Hebrew, or Strong's codes word-by-word into English."""
    return await _translate_text_impl(payload.text, db)


@router.get("/translate")
async def translate_get(
    text: str = Query(..., min_length=1, description="Greek, Hebrew, or Strong's text to translate"),
    db: AsyncSession = Depends(get_db),
):
    """Translate Greek, Hebrew, or Strong's codes word-by-word into English."""
    return await _translate_text_impl(text, db)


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
                f"Run: docker exec morelikejesus-backend python -m app.scripts.seed_interlinear"
            ),
        )

    word_dicts = [_word_to_dict(w) for w in words]
    testament = words[0].testament if words else "OT"
    book_name = _BOOK_NUM_TO_NAME.get(book_num, book)
    return {
        "book":       book_name,
        "chapter":    chapter,
        "verse":      verse,
        "testament":  testament,
        "direction":  "rtl" if testament == "OT" else "ltr",
        "script":     "Hebrew" if testament == "OT" else "Greek",
        "literal_en": _assemble_literal_en(word_dicts),
        "attribution": "STEPBible.org / Tyndale House Cambridge — CC BY 4.0",
        "words":      word_dicts,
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
                "Run: docker exec morelikejesus-backend python -m app.scripts.seed_interlinear"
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
            {"verse": v, "literal_en": _assemble_literal_en(ws), "words": ws}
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
        .where(or_(InterlinearWord.strongs == code, InterlinearWord.gloss_en.like(f"{code}=%")))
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
