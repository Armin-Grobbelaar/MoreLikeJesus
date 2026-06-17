"""Canonical Bible book list and metadata used throughout the app."""

BOOKS = [
    {"id": 1,  "name": "Genesis",        "abbrev": "Gen", "testament": "OT", "chapters": 50},
    {"id": 2,  "name": "Exodus",         "abbrev": "Exo", "testament": "OT", "chapters": 40},
    {"id": 3,  "name": "Leviticus",      "abbrev": "Lev", "testament": "OT", "chapters": 27},
    {"id": 4,  "name": "Numbers",        "abbrev": "Num", "testament": "OT", "chapters": 36},
    {"id": 5,  "name": "Deuteronomy",    "abbrev": "Deu", "testament": "OT", "chapters": 34},
    {"id": 6,  "name": "Joshua",         "abbrev": "Jos", "testament": "OT", "chapters": 24},
    {"id": 7,  "name": "Judges",         "abbrev": "Jdg", "testament": "OT", "chapters": 21},
    {"id": 8,  "name": "Ruth",           "abbrev": "Rut", "testament": "OT", "chapters": 4},
    {"id": 9,  "name": "1 Samuel",       "abbrev": "1Sa", "testament": "OT", "chapters": 31},
    {"id": 10, "name": "2 Samuel",       "abbrev": "2Sa", "testament": "OT", "chapters": 24},
    {"id": 11, "name": "1 Kings",        "abbrev": "1Ki", "testament": "OT", "chapters": 22},
    {"id": 12, "name": "2 Kings",        "abbrev": "2Ki", "testament": "OT", "chapters": 25},
    {"id": 13, "name": "1 Chronicles",   "abbrev": "1Ch", "testament": "OT", "chapters": 29},
    {"id": 14, "name": "2 Chronicles",   "abbrev": "2Ch", "testament": "OT", "chapters": 36},
    {"id": 15, "name": "Ezra",           "abbrev": "Ezr", "testament": "OT", "chapters": 10},
    {"id": 16, "name": "Nehemiah",       "abbrev": "Neh", "testament": "OT", "chapters": 13},
    {"id": 17, "name": "Esther",         "abbrev": "Est", "testament": "OT", "chapters": 10},
    {"id": 18, "name": "Job",            "abbrev": "Job", "testament": "OT", "chapters": 42},
    {"id": 19, "name": "Psalms",         "abbrev": "Psa", "testament": "OT", "chapters": 150},
    {"id": 20, "name": "Proverbs",       "abbrev": "Pro", "testament": "OT", "chapters": 31},
    {"id": 21, "name": "Ecclesiastes",   "abbrev": "Ecc", "testament": "OT", "chapters": 12},
    {"id": 22, "name": "Song of Solomon","abbrev": "Son", "testament": "OT", "chapters": 8},
    {"id": 23, "name": "Isaiah",         "abbrev": "Isa", "testament": "OT", "chapters": 66},
    {"id": 24, "name": "Jeremiah",       "abbrev": "Jer", "testament": "OT", "chapters": 52},
    {"id": 25, "name": "Lamentations",   "abbrev": "Lam", "testament": "OT", "chapters": 5},
    {"id": 26, "name": "Ezekiel",        "abbrev": "Eze", "testament": "OT", "chapters": 48},
    {"id": 27, "name": "Daniel",         "abbrev": "Dan", "testament": "OT", "chapters": 12},
    {"id": 28, "name": "Hosea",          "abbrev": "Hos", "testament": "OT", "chapters": 14},
    {"id": 29, "name": "Joel",           "abbrev": "Joe", "testament": "OT", "chapters": 3},
    {"id": 30, "name": "Amos",           "abbrev": "Amo", "testament": "OT", "chapters": 9},
    {"id": 31, "name": "Obadiah",        "abbrev": "Oba", "testament": "OT", "chapters": 1},
    {"id": 32, "name": "Jonah",          "abbrev": "Jon", "testament": "OT", "chapters": 4},
    {"id": 33, "name": "Micah",          "abbrev": "Mic", "testament": "OT", "chapters": 7},
    {"id": 34, "name": "Nahum",          "abbrev": "Nah", "testament": "OT", "chapters": 3},
    {"id": 35, "name": "Habakkuk",       "abbrev": "Hab", "testament": "OT", "chapters": 3},
    {"id": 36, "name": "Zephaniah",      "abbrev": "Zep", "testament": "OT", "chapters": 3},
    {"id": 37, "name": "Haggai",         "abbrev": "Hag", "testament": "OT", "chapters": 2},
    {"id": 38, "name": "Zechariah",      "abbrev": "Zec", "testament": "OT", "chapters": 14},
    {"id": 39, "name": "Malachi",        "abbrev": "Mal", "testament": "OT", "chapters": 4},
    {"id": 40, "name": "Matthew",        "abbrev": "Mat", "testament": "NT", "chapters": 28},
    {"id": 41, "name": "Mark",           "abbrev": "Mar", "testament": "NT", "chapters": 16},
    {"id": 42, "name": "Luke",           "abbrev": "Luk", "testament": "NT", "chapters": 24},
    {"id": 43, "name": "John",           "abbrev": "Joh", "testament": "NT", "chapters": 21},
    {"id": 44, "name": "Acts",           "abbrev": "Act", "testament": "NT", "chapters": 28},
    {"id": 45, "name": "Romans",         "abbrev": "Rom", "testament": "NT", "chapters": 16},
    {"id": 46, "name": "1 Corinthians",  "abbrev": "1Co", "testament": "NT", "chapters": 16},
    {"id": 47, "name": "2 Corinthians",  "abbrev": "2Co", "testament": "NT", "chapters": 13},
    {"id": 48, "name": "Galatians",      "abbrev": "Gal", "testament": "NT", "chapters": 6},
    {"id": 49, "name": "Ephesians",      "abbrev": "Eph", "testament": "NT", "chapters": 6},
    {"id": 50, "name": "Philippians",    "abbrev": "Php", "testament": "NT", "chapters": 4},
    {"id": 51, "name": "Colossians",     "abbrev": "Col", "testament": "NT", "chapters": 4},
    {"id": 52, "name": "1 Thessalonians","abbrev": "1Th", "testament": "NT", "chapters": 5},
    {"id": 53, "name": "2 Thessalonians","abbrev": "2Th", "testament": "NT", "chapters": 3},
    {"id": 54, "name": "1 Timothy",      "abbrev": "1Ti", "testament": "NT", "chapters": 6},
    {"id": 55, "name": "2 Timothy",      "abbrev": "2Ti", "testament": "NT", "chapters": 4},
    {"id": 56, "name": "Titus",          "abbrev": "Tit", "testament": "NT", "chapters": 3},
    {"id": 57, "name": "Philemon",       "abbrev": "Phm", "testament": "NT", "chapters": 1},
    {"id": 58, "name": "Hebrews",        "abbrev": "Heb", "testament": "NT", "chapters": 13},
    {"id": 59, "name": "James",          "abbrev": "Jas", "testament": "NT", "chapters": 5},
    {"id": 60, "name": "1 Peter",        "abbrev": "1Pe", "testament": "NT", "chapters": 5},
    {"id": 61, "name": "2 Peter",        "abbrev": "2Pe", "testament": "NT", "chapters": 3},
    {"id": 62, "name": "1 John",         "abbrev": "1Jo", "testament": "NT", "chapters": 5},
    {"id": 63, "name": "2 John",         "abbrev": "2Jo", "testament": "NT", "chapters": 1},
    {"id": 64, "name": "3 John",         "abbrev": "3Jo", "testament": "NT", "chapters": 1},
    {"id": 65, "name": "Jude",           "abbrev": "Jud", "testament": "NT", "chapters": 1},
    {"id": 66, "name": "Revelation",     "abbrev": "Rev", "testament": "NT", "chapters": 22},
]

BOOK_ID_MAP     = {b["id"]: b for b in BOOKS}
BOOK_NAME_MAP   = {b["name"].lower(): b for b in BOOKS}
BOOK_ABBREV_MAP = {b["abbrev"].lower(): b for b in BOOKS}


def get_book_by_id(book_id: int):
    return BOOK_ID_MAP.get(book_id)


def get_book_by_name(name: str):
    n = name.lower().strip()
    return BOOK_NAME_MAP.get(n) or BOOK_ABBREV_MAP.get(n)


# ─── Translation Catalogue ────────────────────────────────────────────────────
# source values:
#   "local-db"   — seeded into PostgreSQL bible_text table (fully offline)
#   "selfhosted" — served by samhaswon/selfhosted-bible container
#   "go-api"     — served by rkeplin/bible-go-api container (MariaDB)
#   "esv-api"    — Crossway ESV API (online, cached locally ≤490 verses)

TRANSLATIONS = [
    # ── English — PostgreSQL (local-db, seeded on startup) ──────────────────
    {"id": "KJV",    "name": "King James Version (1769)",        "source": "local-db",   "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "ASV",    "name": "American Standard Version (1901)", "source": "local-db",   "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "BBE",    "name": "Bible in Basic English",           "source": "local-db",   "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "Darby",  "name": "Darby Bible (1889)",               "source": "local-db",   "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "WEB",    "name": "World English Bible",              "source": "local-db",   "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "YLT",    "name": "Young's Literal Translation",      "source": "local-db",   "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "BSB",    "name": "Berean Standard Bible",            "source": "local-db",   "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "CPDV",   "name": "Catholic Public Domain Version",   "source": "local-db",   "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "JPS",    "name": "JPS Old Testament (1917)",         "source": "local-db",   "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    # ── English — selfhosted-bible container ────────────────────────────────
    {"id": "AMP",    "name": "Amplified Bible",                  "source": "selfhosted", "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "CSB",    "name": "Christian Standard Bible",         "source": "selfhosted", "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "DRA",    "name": "Douay-Rheims 1899",                "source": "selfhosted", "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "GENEVA", "name": "Geneva Bible (1599)",              "source": "selfhosted", "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "LSB",    "name": "Legacy Standard Bible",            "source": "selfhosted", "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "MSG",    "name": "The Message",                      "source": "selfhosted", "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "NASB",   "name": "New American Standard Bible",      "source": "selfhosted", "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "NET",    "name": "New English Translation",          "source": "selfhosted", "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "NIV",    "name": "New International Version",        "source": "selfhosted", "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "NKJV",   "name": "New King James Version",           "source": "selfhosted", "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "NLT",    "name": "New Living Translation",           "source": "selfhosted", "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    {"id": "RSV",    "name": "Revised Standard Version",         "source": "selfhosted", "language": "en", "language_name": "English",         "offline": True,  "direction": "ltr"},
    # ── English — ESV (online API, cached locally) ───────────────────────────
    {"id": "ESV",    "name": "English Standard Version",         "source": "esv-api",    "language": "en", "language_name": "English",         "offline": False, "direction": "ltr",
     "copyright": "ESV® Bible © 2001 Crossway. All rights reserved."},
    # ── Afrikaans (SWORD AFR1953 — optional import, non-commercial only) ─────
    {"id": "AFR1953","name": "Afrikaans Bybel 1933/1953",        "source": "local-db",   "language": "af", "language_name": "Afrikaans",        "offline": True,  "direction": "ltr",
     "note": "Run: docker exec bible-backend python -m app.scripts.import_sword_afr"},
    # ── Hebrew ───────────────────────────────────────────────────────────────
    {"id": "HebModern","name": "Modern Hebrew Bible (עברית)",    "source": "local-db",   "language": "he", "language_name": "Hebrew",           "offline": True,  "direction": "rtl"},
    # ── Greek ────────────────────────────────────────────────────────────────
    {"id": "Byz",       "name": "Byzantine Greek NT (2013)",     "source": "local-db",   "language": "grc","language_name": "Greek (NT only)",   "offline": True,  "direction": "ltr"},
    {"id": "GreVamvas", "name": "Modern Greek — Vamvas 1850",    "source": "local-db",   "language": "el", "language_name": "Greek (Modern)",   "offline": True,  "direction": "ltr"},
    # ── German ───────────────────────────────────────────────────────────────
    {"id": "GerElb1871","name": "Elberfelder Bibel (1871)",      "source": "local-db",   "language": "de", "language_name": "German",           "offline": True,  "direction": "ltr"},
    {"id": "GerMenge",  "name": "Menge-Bibel (1939)",            "source": "local-db",   "language": "de", "language_name": "German",           "offline": True,  "direction": "ltr"},
    {"id": "GerSch",    "name": "Schlachter Bibel (1951)",       "source": "local-db",   "language": "de", "language_name": "German",           "offline": True,  "direction": "ltr"},
    # ── French ───────────────────────────────────────────────────────────────
    {"id": "FreCrampon",  "name": "Bible Crampon (1923)",        "source": "local-db",   "language": "fr", "language_name": "French",           "offline": True,  "direction": "ltr"},
    {"id": "FreBBB",      "name": "Bible Bovet Bonnet (1900)",   "source": "local-db",   "language": "fr", "language_name": "French",           "offline": True,  "direction": "ltr"},
    {"id": "FreBDM1744",  "name": "Bible David Martin (1744)",   "source": "local-db",   "language": "fr", "language_name": "French",           "offline": True,  "direction": "ltr"},
    # ── Dutch ────────────────────────────────────────────────────────────────
    {"id": "DutSVV",    "name": "Statenvertaling (Dutch)",       "source": "local-db",   "language": "nl", "language_name": "Dutch",            "offline": True,  "direction": "ltr"},
    # ── Spanish ──────────────────────────────────────────────────────────────
    {"id": "SpaSantiago","name": "Santa Biblia (Spanish)",       "source": "local-db",   "language": "es", "language_name": "Spanish",          "offline": True,  "direction": "ltr"},
    # ── Chinese ──────────────────────────────────────────────────────────────
    {"id": "ChiUn",     "name": "Chinese Union Version 和合本",  "source": "local-db",   "language": "zh", "language_name": "Chinese",          "offline": True,  "direction": "ltr"},
    # ── Other Languages ──────────────────────────────────────────────────────
    {"id": "Haitian",        "name": "Haitian Creole Bible",    "source": "local-db",   "language": "ht", "language_name": "Haitian Creole",   "offline": True,  "direction": "ltr"},
    {"id": "ArmEastern",     "name": "Armenian Eastern Bible",  "source": "local-db",   "language": "hy", "language_name": "Armenian",         "offline": True,  "direction": "ltr"},
    {"id": "Esperanto",      "name": "Esperanto Bible",         "source": "local-db",   "language": "eo", "language_name": "Esperanto",        "offline": True,  "direction": "ltr"},
    {"id": "CzeBKR",         "name": "Czech Kralicka",          "source": "local-db",   "language": "cs", "language_name": "Czech",            "offline": True,  "direction": "ltr"},
    {"id": "DaOT1871NT1907", "name": "Danish Bible OT1871+NT1907","source":"local-db",  "language": "da", "language_name": "Danish",           "offline": True,  "direction": "ltr"},
    {"id": "Est",            "name": "Estonian Bible",          "source": "local-db",   "language": "et", "language_name": "Estonian",         "offline": True,  "direction": "ltr"},
]

# ─── Quick-lookup helpers ─────────────────────────────────────────────────────
TRANSLATION_MAP = {t["id"]: t for t in TRANSLATIONS}
LOCAL_DB_CODES  = {t["id"] for t in TRANSLATIONS if t["source"] == "local-db"}
RTL_CODES       = {t["id"] for t in TRANSLATIONS if t.get("direction") == "rtl"}


def get_translation(code: str) -> dict | None:
    return TRANSLATION_MAP.get(code)


def is_local_db(code: str) -> bool:
    """True when the translation is served from the local PostgreSQL bible_text table."""
    return code in LOCAL_DB_CODES


def is_rtl(code: str) -> bool:
    """True for right-to-left scripts (Hebrew, Arabic, etc.)."""
    return code in RTL_CODES
