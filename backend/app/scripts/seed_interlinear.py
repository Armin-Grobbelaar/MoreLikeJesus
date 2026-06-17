#!/usr/bin/env python3
"""
seed_interlinear.py — Downloads and imports STEPBible TAHOT (Hebrew OT) and TAGNT (Greek NT)
into the interlinear_word MariaDB table.

Data source: STEPBible-Data by Tyndale House Cambridge
License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
Attribution: STEP Bible (www.STEPBible.org) / Tyndale House Cambridge

Files downloaded from:
  github.com/STEPBible/STEPBible-Data/tree/master/Translators%20Amalgamated%20OT%2BNT

Usage:
    python -m app.scripts.seed_interlinear          # all books
    python -m app.scripts.seed_interlinear --test   # Genesis 1 only (quick test)
"""

import asyncio
import logging
import os
import re
import sys

import aiomysql
import httpx

from app.scripts.interlinear_glosses import get_glosses
from app.scripts.interlinear_morphology import decode_morphology

log = logging.getLogger("seed_interlinear")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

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

GITHUB_BASE = (
    "https://raw.githubusercontent.com/STEPBible/STEPBible-Data/master/"
    "Translators%20Amalgamated%20OT%2BNT/"
)

HEBREW_FILES = [
    "TAHOT%20Gen-Deu%20-%20Translators%20Amalgamated%20Hebrew%20OT%20-%20STEPBible.org%20CC%20BY.txt",
    "TAHOT%20Jos-Est%20-%20Translators%20Amalgamated%20Hebrew%20OT%20-%20STEPBible.org%20CC%20BY.txt",
    "TAHOT%20Job-Sng%20-%20Translators%20Amalgamated%20Hebrew%20OT%20-%20STEPBible.org%20CC%20BY.txt",
    "TAHOT%20Isa-Mal%20-%20Translators%20Amalgamated%20Hebrew%20OT%20-%20STEPBible.org%20CC%20BY.txt",
]

GREEK_FILES = [
    "TAGNT%20Mat-Jhn%20-%20Translators%20Amalgamated%20Greek%20NT%20-%20STEPBible.org%20CC-BY.txt",
    "TAGNT%20Act-Rev%20-%20Translators%20Amalgamated%20Greek%20NT%20-%20STEPBible.org%20CC-BY.txt",
]

# STEPBible abbreviated book names → canonical book numbers
BOOK_ABBREV_OVERRIDES = {
    "Gen": 1, "Exo": 2, "Lev": 3, "Num": 4, "Deu": 5,
    "Jos": 6, "Jdg": 7, "Rut": 8, "1Sa": 9, "2Sa": 10,
    "1Ki": 11, "2Ki": 12, "1Ch": 13, "2Ch": 14, "Ezr": 15,
    "Neh": 16, "Est": 17, "Job": 18, "Psa": 19, "Pro": 20,
    "Ecc": 21, "Sol": 22, "Isa": 23, "Jer": 24, "Lam": 25,
    "Eze": 26, "Dan": 27, "Hos": 28, "Joe": 29, "Amo": 30,
    "Oba": 31, "Jon": 32, "Mic": 33, "Nah": 34, "Hab": 35,
    "Zep": 36, "Hag": 37, "Zec": 38, "Mal": 39,
    # NT
    "Mat": 40, "Mar": 41, "Luk": 42, "Joh": 43, "Act": 44,
    "Rom": 45, "1Co": 46, "2Co": 47, "Gal": 48, "Eph": 49,
    "Php": 50, "Col": 51, "1Th": 52, "2Th": 53, "1Ti": 54,
    "2Ti": 55, "Tit": 56, "Phm": 57, "Heb": 58, "Jas": 59,
    "1Pe": 60, "2Pe": 61, "1Jo": 62, "2Jo": 63, "3Jo": 64,
    "Jud": 65, "Rev": 66,
    # Alternative forms in STEPBible
    "Mrk": 41, "Lke": 42, "Jhn": 43, "Rth": 8, "Sg": 22,
    "Phl": 57, "1Jn": 62, "2Jn": 63, "3Jn": 64, "Jde": 65,
}

REF_PATTERN = re.compile(r'^=?([A-Za-z0-9]+)\.(\d+)\.(\d+)')


def book_num(abbrev: str) -> int | None:
    return BOOK_ABBREV_OVERRIDES.get(abbrev)



# New format: each word is ONE tab-separated line.
# Col 0: Gen.1.1#01=L  (reference + word-number + text-type)
# Col 1: Hebrew/Greek word (with / separating prefix/root/suffix)
# Col 2: Transliteration
# Col 3: English gloss
# Col 4: Strong's codes  e.g. H9003/{H7225G}
# Col 5: Morphology code e.g. HR/Ncfsa
# Col 6+: lexicon definitions (ignored)
# Lines starting with # are comments/headers. Blank lines skipped.

DATA_LINE_PATTERN = re.compile(r'^([A-Za-z0-9]+)\.(\d+)\.(\d+)#(\d+)=')


def parse_stepbible_file(content: str, testament: str, test_mode: bool = False) -> list[tuple]:
    """
    Parse a STEPBible TAHOT/TAGNT tab-delimited file.

    Each word occupies exactly one line:
      Gen.1.1#01=L  <TAB> Hebrew  <TAB> Translit  <TAB> Gloss  <TAB> Strongs  <TAB> Morph  <TAB> ...

    Reference lines (starting with #) and blank lines are skipped.
    """
    rows: list[tuple] = []

    for line in content.splitlines():
        line = line.rstrip()
        if not line or line.startswith("#"):
            continue

        # Only process lines that start with a book.chapter.verse#word reference
        m = DATA_LINE_PATTERN.match(line)
        if not m:
            continue

        abbrev   = m.group(1)
        chap     = int(m.group(2))
        verse    = int(m.group(3))
        word_num = int(m.group(4))

        bn = book_num(abbrev)
        if bn is None:
            continue

        if test_mode and bn == 1 and chap > 1:
            break  # Genesis 1 only in test mode

        parts = line.split("\t")
        if len(parts) < 4:
            continue

        # Strip prefix/suffix separators to get the root word
        original = parts[1].strip().replace("/", "").replace("\\", "")
        translit = parts[2].strip() if len(parts) > 2 else ""
        gloss_en = parts[3].strip() if len(parts) > 3 else ""
        strongs  = parts[4].strip() if len(parts) > 4 else ""
        grammar  = parts[5].strip() if len(parts) > 5 else ""

        if not original:
            continue

        # Extract primary Strong's number from e.g. "H9003/{H7225G}" → "H7225G"
        # Prefer the curly-bracketed root over prefix tags (H9003 = grammatical marker)
        root_match = re.search(r'\{(H\d+[A-Za-z]?|G\d+[A-Za-z]?)\}', strongs)
        if root_match:
            strongs_primary = root_match.group(1)
        else:
            # Fall back to first code, strip curly braces
            raw = strongs.split()[0] if strongs else ""
            strongs_primary = re.sub(r'[{}]', '', raw)

        # Clean up gloss — remove <angle> and [square] brackets
        gloss_en = re.sub(r'[<\[>\\\]', '', gloss_en).strip() if gloss_en else ""

        # Decode morphology
        grammar_en = decode_morphology(grammar, testament)

        # Multilingual glosses
        multi = get_glosses(strongs_primary)
        gloss_af = multi.get("af")
        gloss_de = multi.get("de")
        gloss_fr = multi.get("fr")
        gloss_nl = multi.get("nl")

        rows.append((
            testament,
            bn,
            chap,
            verse,
            word_num,
            original,
            translit or None,
            strongs_primary or None,
            grammar or None,
            grammar_en or None,
            gloss_en or None,
            gloss_af,
            gloss_de,
            gloss_fr,
            gloss_nl,
            None,   # lemma
        ))

    return rows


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


async def create_table(pool: aiomysql.Pool) -> None:
    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            await cur.execute("""
                CREATE TABLE IF NOT EXISTS interlinear_word (
                    id          BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
                    testament   VARCHAR(2)   NOT NULL,
                    book_number SMALLINT     NOT NULL,
                    chapter     SMALLINT     NOT NULL,
                    verse       SMALLINT     NOT NULL,
                    word_num    SMALLINT     NOT NULL,
                    original    TEXT         NOT NULL,
                    translit    TEXT,
                    strongs     VARCHAR(12),
                    grammar_code TEXT,
                    grammar_en  TEXT,
                    gloss_en    TEXT,
                    gloss_af    TEXT,
                    gloss_de    TEXT,
                    gloss_fr    TEXT,
                    gloss_nl    TEXT,
                    lemma       TEXT,
                    UNIQUE KEY uq_interlinear_word (testament, book_number, chapter, verse, word_num)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            try:
                await cur.execute("""
                    CREATE INDEX ix_interlinear_ref
                        ON interlinear_word (book_number, chapter, verse)
                """)
            except Exception:
                pass  # Index already exists
            try:
                await cur.execute("""
                    CREATE INDEX ix_interlinear_strongs
                        ON interlinear_word (strongs)
                """)
            except Exception:
                pass  # Index already exists
        await conn.commit()


async def seed_file(
    pool: aiomysql.Pool,
    url: str,
    testament: str,
    test_mode: bool,
    client: httpx.AsyncClient,
) -> int:
    log.info("Downloading %s …", url.split("/")[-1].replace("%20", " "))
    try:
        resp = await client.get(url, timeout=120.0)
        resp.raise_for_status()
    except Exception as e:
        log.error("  ✗ Download failed: %s", e)
        return 0

    content = resp.text
    log.info("  Parsing %d bytes …", len(content.encode()))
    rows = parse_stepbible_file(content, testament, test_mode)
    log.info("  Parsed %d word entries", len(rows))

    if not rows:
        return 0

    CHUNK = 2000
    inserted = 0
    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            for i in range(0, len(rows), CHUNK):
                chunk = rows[i:i + CHUNK]
                await cur.executemany(
                    """INSERT IGNORE INTO interlinear_word
                       (testament, book_number, chapter, verse, word_num,
                        original, translit, strongs, grammar_code, grammar_en,
                        gloss_en, gloss_af, gloss_de, gloss_fr, gloss_nl, lemma)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    chunk,
                )
                inserted += len(chunk)
        await conn.commit()

    log.info("  ✓ Inserted %d rows (%s)", inserted, testament)
    return inserted


async def main(test_mode: bool = False) -> None:
    log.info("══════════════════════════════════════════")
    log.info("  Interlinear Seeder — STEPBible CC BY 4.0")
    log.info("  Attribution: STEPBible.org / Tyndale House Cambridge")
    log.info("══════════════════════════════════════════")

    await wait_for_db()

    pool = await aiomysql.create_pool(**DB_PARAMS, minsize=1, maxsize=3)

    try:
        await create_table(pool)
    except Exception:
        log.info("interlinear_word table already exists (index may already be created).")

    # Check if BOTH OT and NT are already seeded
    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            await cur.execute("SELECT COUNT(*) FROM interlinear_word WHERE testament='OT'")
            row = await cur.fetchone()
            ot_count = row[0] if row else 0
            await cur.execute("SELECT COUNT(*) FROM interlinear_word WHERE testament='NT'")
            row = await cur.fetchone()
            nt_count = row[0] if row else 0

    if ot_count and ot_count > 1000 and nt_count and nt_count > 1000 and not test_mode:
        log.info("✓ Interlinear already seeded (OT=%d NT=%d). Skipping.", ot_count, nt_count)
        pool.close()
        await pool.wait_closed()
        return
    if ot_count:
        log.info("Partial data found (OT=%d, NT=%d) — will fill missing testament(s).", ot_count, nt_count)

    total = 0
    async with httpx.AsyncClient(follow_redirects=True, timeout=120.0) as client:
        for filename in HEBREW_FILES:
            url = GITHUB_BASE + filename
            total += await seed_file(pool, url, "OT", test_mode, client)
            if test_mode:
                break  # One file is enough for Genesis 1

        if not test_mode:
            for filename in GREEK_FILES:
                url = GITHUB_BASE + filename
                total += await seed_file(pool, url, "NT", test_mode, client)

    log.info("══════════════════════════════════════════")
    log.info("✓ Interlinear seeding complete — %d words total", total)
    log.info("══════════════════════════════════════════")
    pool.close()
    await pool.wait_closed()


if __name__ == "__main__":
    test = "--test" in sys.argv
    asyncio.run(main(test))
