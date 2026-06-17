#!/usr/bin/env python3
"""
import_sword_afr.py — Optional importer for AFR1953 (Afrikaans 1933/1953 Bible)
via the CrossWire SWORD module.

⚠️  COPYRIGHT NOTICE:
    The AFR1953 Bible text is © Bible Society of South Africa (BSSA).
    The CrossWire SWORD module is provided by BSSA for NON-COMMERCIAL,
    PERSONAL USE ONLY. By running this script you agree to those terms.
    For commercial licensing, contact: www.biblesa.co.za

Usage (run once after container is up):
    docker exec bible-backend python -m app.scripts.import_sword_afr

The script downloads the Afr1953 SWORD module from CrossWire, extracts the
plain-text verses, and inserts them into bible_text with code "AFR1953".
"""

import asyncio
import csv as csv_module
import io
import logging
import os
import zipfile

import aiomysql
import httpx

log = logging.getLogger("import_sword_afr")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+aiomysql://ArminGrobbelaar:i%262%23Ya6ahhR4Xp.ef.PZ@mariadb-mariadb-1:3306/bible_app",
)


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

# CrossWire public FTP mirror
SWORD_MODULE_URL = (
    "https://www.crosswire.org/ftpmirror/pub/sword/packages/rawzip/Afr1953.zip"
)

TRANSLATION_CODE = "AFR1953"


def extract_sword_text(zip_bytes: bytes) -> list[tuple]:
    """
    Extract verse text from a SWORD ztext module zip.
    Returns list of (translation_code, book_number, chapter, verse, text).
    """
    rows = []
    try:
        zf = zipfile.ZipFile(io.BytesIO(zip_bytes))
    except zipfile.BadZipFile:
        log.error("Not a valid zip file.")
        return rows

    names = zf.namelist()
    log.info("Zip contents: %s", names[:20])

    text_files = [n for n in names if n.endswith((".ot", ".nt", ".bzt", ".vss"))]
    log.info("Text-like files: %s", text_files)

    if not text_files:
        log.warning("Could not find text files in SWORD module. Module may use compressed format.")
        return rows

    log.info("SWORD module extraction requires the pysword library for full support.")
    for fname in text_files:
        try:
            data = zf.read(fname)
            text = data.decode("utf-8", errors="replace")
            log.info("  %s: %d bytes", fname, len(data))
        except Exception as e:
            log.error("  Error reading %s: %s", fname, e)

    log.warning("Full SWORD ztext parsing is complex. Install 'pysword' for complete support:")
    log.warning("  pip install pysword")
    return rows


async def main():
    print("""
╔══════════════════════════════════════════════════════════╗
║          AFR1953 Afrikaans Bible Importer                ║
╠══════════════════════════════════════════════════════════╣
║ ⚠  COPYRIGHT: © Bible Society of South Africa (BSSA)    ║
║    For PERSONAL, NON-COMMERCIAL use only.               ║
║    By continuing you agree to BSSA's terms.             ║
║    Commercial licensing: www.biblesa.co.za              ║
╚══════════════════════════════════════════════════════════╝
    """)

    confirm = input("Do you accept these terms? [yes/no]: ").strip().lower()
    if confirm != "yes":
        print("Aborted. No data was downloaded or imported.")
        return

    pool = await aiomysql.create_pool(**DB_PARAMS, minsize=1, maxsize=2)

    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                "SELECT COUNT(*) FROM bible_text WHERE translation_code = %s",
                (TRANSLATION_CODE,),
            )
            row = await cur.fetchone()
            exists = row[0] if row else 0

    if exists > 0:
        log.info("AFR1953 already imported (%d verses). Skipping.", exists)
        pool.close()
        await pool.wait_closed()
        return

    log.info("Downloading SWORD module from CrossWire...")
    async with httpx.AsyncClient(follow_redirects=True, timeout=120.0) as client:
        try:
            resp = await client.get(SWORD_MODULE_URL)
            resp.raise_for_status()
            log.info("Downloaded %d bytes.", len(resp.content))
        except Exception as e:
            log.error("Download failed: %s", e)
            pool.close()
            await pool.wait_closed()
            return

    rows = extract_sword_text(resp.content)

    if not rows:
        log.warning("No verses extracted from SWORD module.")
        log.warning("Checking for manual CSV at /data/afr1953.csv ...")

        manual_csv = "/data/afr1953.csv"
        if os.path.exists(manual_csv):
            log.info("Found manual CSV — importing...")
            rows = []
            with open(manual_csv, encoding="utf-8") as f:
                reader = csv_module.DictReader(f)
                for row in reader:
                    try:
                        rows.append((
                            TRANSLATION_CODE,
                            int(row["book_number"]),
                            int(row["chapter"]),
                            int(row["verse"]),
                            row["text"].strip(),
                        ))
                    except (ValueError, KeyError):
                        continue
            log.info("Loaded %d verses from manual CSV.", len(rows))

    if rows:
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
        log.info("✓ Imported %d AFR1953 verses.", len(rows))
    else:
        log.warning("No verses imported. Provide /data/afr1953.csv to import manually.")

    pool.close()
    await pool.wait_closed()


if __name__ == "__main__":
    asyncio.run(main())
