#!/usr/bin/env python3
"""
seed_bibles.py — Downloads and imports Bible translations into PostgreSQL.

Sources:
  - scrollmapper/bible_databases (GitHub) — 140+ free translations (CSV format)
  - Optional: CrossWire SWORD AFR1953 module (non-commercial personal use only)

CSV format from scrollmapper (formats/csv/NAME.csv):
  Two variants found in the wild:
    1. Numeric: id, b (int 1-66), c, v, t
    2. Named:   Book (string "Genesis"), Chapter, Verse, Text

Run: python -m app.scripts.seed_bibles
"""

import asyncio
import csv
import io
import logging
import os
import sys
import time
import zipfile
from dataclasses import dataclass
from typing import Optional

import asyncpg
import httpx

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("seed_bibles")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:changeme@postgres_container:5432/bible_app",
)
# asyncpg uses postgresql:// not postgresql+asyncpg://
PG_DSN = DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")

SCROLLMAPPER_BASE = (
    "https://raw.githubusercontent.com/scrollmapper/bible_databases/master/formats/csv"
)

# Book name → number map (handles both English and transliterated names)
BOOK_NAME_MAP: dict[str, int] = {
    "genesis": 1, "gen": 1,
    "exodus": 2, "exo": 2, "exod": 2,
    "leviticus": 3, "lev": 3,
    "numbers": 4, "num": 4,
    "deuteronomy": 5, "deu": 5, "deut": 5,
    "joshua": 6, "jos": 6, "josh": 6,
    "judges": 7, "jdg": 7, "judg": 7,
    "ruth": 8, "rut": 8,
    "1 samuel": 9, "1samuel": 9, "1sa": 9, "i samuel": 9,
    "2 samuel": 10, "2samuel": 10, "2sa": 10, "ii samuel": 10,
    "1 kings": 11, "1kings": 11, "1ki": 11, "i kings": 11,
    "2 kings": 12, "2kings": 12, "2ki": 12, "ii kings": 12,
    "1 chronicles": 13, "1chronicles": 13, "1ch": 13, "i chronicles": 13,
    "2 chronicles": 14, "2chronicles": 14, "2ch": 14, "ii chronicles": 14,
    "ezra": 15, "ezr": 15,
    "nehemiah": 16, "neh": 16,
    "esther": 17, "est": 17, "esth": 17,
    "job": 18,
    "psalms": 19, "psalm": 19, "psa": 19, "ps": 19,
    "proverbs": 20, "pro": 20, "prov": 20,
    "ecclesiastes": 21, "ecc": 21, "eccl": 21,
    "song of solomon": 22, "song of songs": 22, "son": 22, "sos": 22, "ss": 22,
    "isaiah": 23, "isa": 23,
    "jeremiah": 24, "jer": 24,
    "lamentations": 25, "lam": 25,
    "ezekiel": 26, "eze": 26, "ezek": 26,
    "daniel": 27, "dan": 27,
    "hosea": 28, "hos": 28,
    "joel": 29, "joe": 29,
    "amos": 30, "amo": 30,
    "obadiah": 31, "oba": 31,
    "jonah": 32, "jon": 32,
    "micah": 33, "mic": 33,
    "nahum": 34, "nah": 34,
    "habakkuk": 35, "hab": 35,
    "zephaniah": 36, "zep": 36, "zeph": 36,
    "haggai": 37, "hag": 37,
    "zechariah": 38, "zec": 38, "zech": 38,
    "malachi": 39, "mal": 39,
    "matthew": 40, "mat": 40, "matt": 40,
    "mark": 41, "mar": 41, "mrk": 41,
    "luke": 42, "luk": 42,
    "john": 43, "joh": 43, "jhn": 43,
    "acts": 44, "act": 44,
    "romans": 45, "rom": 45,
    "1 corinthians": 46, "1corinthians": 46, "1co": 46, "i corinthians": 46,
    "2 corinthians": 47, "2corinthians": 47, "2co": 47, "ii corinthians": 47,
    "galatians": 48, "gal": 48,
    "ephesians": 49, "eph": 49,
    "philippians": 50, "php": 50, "phil": 50,
    "colossians": 51, "col": 51,
    "1 thessalonians": 52, "1thessalonians": 52, "1th": 52, "i thessalonians": 52,
    "2 thessalonians": 53, "2thessalonians": 53, "2th": 53, "ii thessalonians": 53,
    "1 timothy": 54, "1timothy": 54, "1ti": 54, "i timothy": 54,
    "2 timothy": 55, "2timothy": 55, "2ti": 55, "ii timothy": 55,
    "titus": 56, "tit": 56,
    "philemon": 57, "phm": 57, "phlm": 57,
    "hebrews": 58, "heb": 58,
    "james": 59, "jas": 59,
    "1 peter": 60, "1peter": 60, "1pe": 60, "i peter": 60,
    "2 peter": 61, "2peter": 61, "2pe": 61, "ii peter": 61,
    "1 john": 62, "1john": 62, "1jo": 62, "i john": 62,
    "2 john": 63, "2john": 63, "2jo": 63, "ii john": 63,
    "3 john": 64, "3john": 64, "3jo": 64, "iii john": 64,
    "jude": 65, "jud": 65,
    "revelation": 66, "rev": 66, "revelations": 66,
}

# ── Catalogue of translations to seed ────────────────────────────────────────
# (our_code, scrollmapper_filename, display_name, language_code, direction)
TRANSLATIONS: list[tuple[str, str, str, str, str]] = [
    # Biblical / Original Languages
    ("HebModern", "HebModern", "Modern Hebrew Bible", "he", "rtl"),
    ("Byz",       "Byz",       "Byzantine Greek NT (2013)", "grc", "ltr"),
    ("GreVamvas", "GreVamvas", "Modern Greek — Vamvas 1850", "el", "ltr"),
    # Afrikaans — NOT in scrollmapper (copyrighted BSSA).
    # See import_sword_afr.py for the optional SWORD AFR1953 importer.
    # German
    ("GerElb1871", "GerElb1871", "Elberfelder Bibel (1871)", "de", "ltr"),
    ("GerMenge",   "GerMenge",   "Menge-Bibel (1939)",        "de", "ltr"),
    ("GerSch",     "GerSch",     "Schlachter Bibel (1951)",   "de", "ltr"),
    # French
    ("FreCrampon",    "FreCrampon",    "Bible Crampon (1923)",          "fr", "ltr"),
    ("FreBBB",        "FreBBB",        "Bible Bovet Bonnet (1900)",     "fr", "ltr"),
    ("FreBDM1744",    "FreBDM1744",    "Bible David Martin (1744)",     "fr", "ltr"),
    # Dutch
    ("DutSVV", "DutSVV", "Statenvertaling (Dutch)", "nl", "ltr"),
    # Spanish
    ("SpaSantiago",  "SpaSantiago",  "Santa Biblia (Spanish)",        "es", "ltr"),
    # Chinese
    ("ChiUn",  "ChiUn",  "Chinese Union Version 和合本",   "zh-hant", "ltr"),
    # Other languages
    ("Haitian",      "Haitian",       "Haitian Creole Bible",          "ht", "ltr"),
    ("ArmEastern",   "ArmEastern",    "Armenian Eastern Bible",        "hy", "ltr"),
    ("Esperanto",    "Esperanto",     "Esperanto Bible",               "eo", "ltr"),
    ("CzeBKR",       "CzeBKR",        "Czech Kralicka",                "cs", "ltr"),
    ("DaOT1871NT1907","DaOT1871NT1907","Danish Bible OT1871+NT1907",   "da", "ltr"),
    ("Est",          "Est",           "Estonian Bible",                "et", "ltr"),
    # Extra English
    ("CPDV",         "CPDV",          "Catholic Public Domain Version","en", "ltr"),
    ("JPS",          "JPS",           "JPS Old Testament (1917)",      "en", "ltr"),
]

# Also seed these via scrollmapper (already served by bible-go-api but good
# to have locally as well for fully-offline fallback):
ENGLISH_FALLBACK: list[tuple[str, str, str, str, str]] = [
    ("KJV",   "KJV",   "King James Version",           "en", "ltr"),
    ("ASV",   "ASV",   "American Standard Version",    "en", "ltr"),
    ("BBE",   "BBE",   "Bible in Basic English",       "en", "ltr"),
    ("WEB",   "WEB",   "World English Bible",          "en", "ltr"),
    ("YLT",   "YLT",   "Young's Literal Translation",  "en", "ltr"),
    ("BSB",   "BSB",   "Berean Standard Bible",        "en", "ltr"),
    ("Darby", "Darby", "Darby Bible (1889)",           "en", "ltr"),
]

ALL_TO_SEED = TRANSLATIONS + ENGLISH_FALLBACK


async def wait_for_postgres(dsn: str, retries: int = 30, delay: float = 2.0):
    """Wait until PostgreSQL is ready."""
    for i in range(retries):
        try:
            conn = await asyncpg.connect(dsn)
            await conn.close()
            log.info("PostgreSQL is ready.")
            return
        except Exception as e:
            log.info("Waiting for PostgreSQL... (%d/%d) — %s", i + 1, retries, e)
            await asyncio.sleep(delay)
    raise RuntimeError("PostgreSQL never became available.")


async def ensure_table(conn: asyncpg.Connection):
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS bible_text (
            id               BIGSERIAL PRIMARY KEY,
            translation_code VARCHAR(30) NOT NULL,
            book_number      INTEGER     NOT NULL,
            chapter          INTEGER     NOT NULL,
            verse            INTEGER     NOT NULL,
            text             TEXT        NOT NULL,
            CONSTRAINT uq_bible_text_ref
                UNIQUE (translation_code, book_number, chapter, verse)
        );
        CREATE INDEX IF NOT EXISTS ix_bible_text_lookup
            ON bible_text (translation_code, book_number, chapter);
    """)
    log.info("bible_text table ensured.")


async def is_seeded(pool: asyncpg.Pool, code: str) -> bool:
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT COUNT(*) AS n FROM bible_text WHERE translation_code = $1 LIMIT 1", code
        )
        return row["n"] > 0


def parse_scrollmapper_csv(raw_text: str, code: str) -> list[tuple]:
    """Parse scrollmapper CSV → list of (code, book_num, chapter, verse, text).

    Handles two column formats:
      - Numeric book IDs: b / book_id columns contain ints (1-66)
      - Named books: Book column contains strings like "Genesis"
    """
    rows = []
    reader = csv.DictReader(io.StringIO(raw_text))
    headers = reader.fieldnames or []

    # Detect column names — scrollmapper uses different names in different files
    def col(candidates):
        for c in candidates:
            if c in headers:
                return c
        return None

    book_col  = col(["Book",  "b", "book",  "book_id"])
    chap_col  = col(["Chapter","c", "chapter"])
    verse_col = col(["Verse", "v", "verse"])
    text_col  = col(["Text",  "t", "text"])

    if not all([book_col, chap_col, verse_col, text_col]):
        log.warning("%s: could not detect columns from %s", code, headers)
        return []

    for row in reader:
        try:
            raw_book = row[book_col].strip()
            # Try integer first (numeric format), then name lookup
            try:
                b = int(raw_book)
            except ValueError:
                b = BOOK_NAME_MAP.get(raw_book.lower(), 0)
            c = int(row[chap_col])
            v = int(row[verse_col])
            t = row[text_col].strip()
            if 1 <= b <= 66 and t:
                rows.append((code, b, c, v, t))
        except (ValueError, KeyError):
            continue
    return rows


async def seed_translation(
    pool: asyncpg.Pool,
    code: str,
    filename: str,
    display: str,
    client: httpx.AsyncClient,
):
    if await is_seeded(pool, code):
        log.info("  ✓ %s already seeded — skipping", code)
        return

    url = f"{SCROLLMAPPER_BASE}/{filename}.csv"
    log.info("  ↓ Downloading %s (%s)…", display, url)
    try:
        resp = await client.get(url, timeout=120.0)
        resp.raise_for_status()
    except Exception as e:
        log.error("  ✗ Failed to download %s: %s", code, e)
        return

    rows = parse_scrollmapper_csv(resp.text, code)
    if not rows:
        log.error("  ✗ No rows parsed for %s", code)
        return

    log.info("  ↑ Inserting %d verses for %s…", len(rows), display)
    t0 = time.monotonic()

    async with pool.acquire() as conn:
        await conn.copy_records_to_table(
            "bible_text",
            records=rows,
            columns=["translation_code", "book_number", "chapter", "verse", "text"],
        )

    elapsed = time.monotonic() - t0
    log.info("  ✓ %s — %d verses in %.1fs", display, len(rows), elapsed)


AFRIKAANS_JSON_URL = (
    "https://raw.githubusercontent.com/godlytalias/Bible-Database/master/Afrikaans/bible.json"
)


async def seed_afrikaans(pool: asyncpg.Pool, client: httpx.AsyncClient):
    """Seed AFR1953 (Afrikaans 1933/1953) from godlytalias/Bible-Database JSON."""
    if await is_seeded(pool, "AFR1953"):
        log.info("  ✓ AFR1953 already seeded — skipping")
        return

    log.info("  ↓ Downloading Afrikaans Bybel 1933/1953 (%s)…", AFRIKAANS_JSON_URL)
    try:
        resp = await client.get(AFRIKAANS_JSON_URL, timeout=120.0)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        log.error("  ✗ Failed to download AFR1953: %s", e)
        return

    books = data.get("Book", []) if isinstance(data, dict) else []
    rows = []
    for b_idx, book_obj in enumerate(books, start=1):
        for c_idx, chap_obj in enumerate(book_obj.get("Chapter", []), start=1):
            for v_idx, verse_obj in enumerate(chap_obj.get("Verse", []), start=1):
                txt = (verse_obj.get("Verse") or "").strip()
                if txt.endswith('"') and not txt.startswith('"'):
                    txt = txt[:-1].strip()
                if txt:
                    rows.append(("AFR1953", b_idx, c_idx, v_idx, txt))

    if not rows:
        log.error("  ✗ No rows parsed for AFR1953")
        return

    async with pool.acquire() as conn:
        await conn.copy_records_to_table(
            "bible_text",
            records=rows,
            columns=["translation_code", "book_number", "chapter", "verse", "text"],
        )
    log.info("  ✓ Afrikaans Bybel 1933/1953 — %d verses seeded", len(rows))


async def main():
    log.info("=" * 60)
    log.info("MoreLikeJesus Bible Seeder — starting")
    log.info("=" * 60)

    await wait_for_postgres(PG_DSN)

    pool = await asyncpg.create_pool(PG_DSN, min_size=1, max_size=4)

    async with pool.acquire() as conn:
        await ensure_table(conn)

    todo = []
    for t in ALL_TO_SEED:
        if not await is_seeded(pool, t[0]):
            todo.append(t)

    afr_missing = not await is_seeded(pool, "AFR1953")
    if not todo and not afr_missing:
        log.info("All translations already seeded — nothing to do.")
        await pool.close()
        return

    log.info("Translations to seed: %d", len(todo) + (1 if afr_missing else 0))

    limits = httpx.Limits(max_connections=4, max_keepalive_connections=2)
    async with httpx.AsyncClient(
        follow_redirects=True,
        limits=limits,
        headers={"User-Agent": "MoreLikeJesus/1.0"},
    ) as client:
        for code, filename, display, _lang, _dir in todo:
            await seed_translation(pool, code, filename, display, client)
        if afr_missing:
            await seed_afrikaans(pool, client)

    await pool.close()
    log.info("=" * 60)
    log.info("Seeding complete!")
    log.info("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
