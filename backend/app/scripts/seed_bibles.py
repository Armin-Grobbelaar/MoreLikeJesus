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

import aiomysql
import httpx

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("seed_bibles")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+aiomysql://ArminGrobbelaar:i%262%23Ya6ahhR4Xp.ef.PZ@mariadb-mariadb-1:3306/bible_app",
)

# Parse aiomysql connection params from DATABASE_URL
# Expected format: mysql+aiomysql://user:pass@host:port/dbname
def _parse_db_url(url: str) -> dict:
    from urllib.parse import urlparse, unquote
    url = url.replace("mysql+aiomysql://", "mysql://")
    p = urlparse(url)
    return {
        "host": p.hostname or "localhost",
        "port": p.port or 3306,
        "user": unquote(p.username or "root"),
        "password": unquote(p.password or ""),
        "db": p.path.lstrip("/"),
        "charset": "utf8mb4",
    }

DB_PARAMS = _parse_db_url(DATABASE_URL)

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


async def wait_for_db(retries: int = 30, delay: float = 2.0):
    """Wait until MariaDB is ready."""
    for i in range(retries):
        try:
            conn = await aiomysql.connect(**DB_PARAMS)
            conn.close()
            log.info("MariaDB is ready.")
            return
        except Exception as e:
            log.info("Waiting for MariaDB... (%d/%d) — %s", i + 1, retries, e)
            await asyncio.sleep(delay)
    raise RuntimeError("MariaDB never became available.")


async def ensure_table(pool: aiomysql.Pool):
    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            await cur.execute("""
                CREATE TABLE IF NOT EXISTS bible_text (
                    id               BIGINT       NOT NULL AUTO_INCREMENT PRIMARY KEY,
                    translation_code VARCHAR(30)  NOT NULL,
                    book_number      INTEGER      NOT NULL,
                    chapter          INTEGER      NOT NULL,
                    verse            INTEGER      NOT NULL,
                    text             TEXT         NOT NULL,
                    UNIQUE KEY uq_bible_text_ref (translation_code, book_number, chapter, verse)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            await cur.execute("""
                CREATE INDEX ix_bible_text_lookup
                ON bible_text (translation_code, book_number, chapter)
            """)
        await conn.commit()
    log.info("bible_text table ensured.")


async def is_seeded(pool: aiomysql.Pool, code: str) -> bool:
    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                "SELECT COUNT(*) FROM bible_text WHERE translation_code = %s LIMIT 1", (code,)
            )
            row = await cur.fetchone()
            return row[0] > 0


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
    pool: aiomysql.Pool,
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

    CHUNK = 2000
    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            for i in range(0, len(rows), CHUNK):
                chunk = rows[i:i + CHUNK]
                await cur.executemany(
                    """INSERT IGNORE INTO bible_text
                       (translation_code, book_number, chapter, verse, text)
                       VALUES (%s, %s, %s, %s, %s)""",
                    chunk,
                )
        await conn.commit()

    elapsed = time.monotonic() - t0
    log.info("  ✓ %s — %d verses in %.1fs", display, len(rows), elapsed)


async def main():
    log.info("=" * 60)
    log.info("Verbum Bible Seeder — starting")
    log.info("=" * 60)

    await wait_for_db()

    pool = await aiomysql.create_pool(**DB_PARAMS, minsize=1, maxsize=4)

    # Handle index-already-exists on first run vs subsequent
    try:
        await ensure_table(pool)
    except Exception:
        log.info("bible_text table already exists (index may already be created).")

    # Check which translations still need seeding
    todo = []
    for t in ALL_TO_SEED:
        if not await is_seeded(pool, t[0]):
            todo.append(t)

    if not todo:
        log.info("All translations already seeded — nothing to do.")
        pool.close()
        await pool.wait_closed()
        return

    log.info("Translations to seed: %d", len(todo))

    limits = httpx.Limits(max_connections=4, max_keepalive_connections=2)
    async with httpx.AsyncClient(
        follow_redirects=True,
        limits=limits,
        headers={"User-Agent": "Verbum-Bible-App/1.0"},
    ) as client:
        for code, filename, display, _lang, _dir in todo:
            await seed_translation(pool, code, filename, display, client)

    pool.close()
    await pool.wait_closed()
    log.info("=" * 60)
    log.info("Seeding complete!")
    log.info("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
