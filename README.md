# MoreLikeJesus

A personal Bible study application with a Greek/Hebrew-to-English interlinear viewer and translator, 20+ translations, notes, highlights, bookmarks, and reading plans, backed by PostgreSQL.

## Features

- 📖 **Multi-translation reader** — KJV, ASV, BBE, WEB, YLT, BSB, Darby, and 15+ more translations
- 🔤 **Greek / Hebrew → English Interlinear & Translator** — Word-for-word Hebrew (OT) and Greek (NT) with:
  - Original script with vowel points / accents
  - Transliteration (romanized pronunciation)
  - English literal translation + Afrikaans, German, French, Dutch glosses
  - Full morphological analysis (verb tense, case, person, etc.)
  - Interactive Greek/Hebrew/Strong's → English word-by-word translator
- 📝 **Notes** — Attach study notes to any verse or chapter
- 🎨 **Highlights** — Color-code verses (yellow, green, blue, pink, purple, orange)
- 🔖 **Bookmarks** — Save and label your place
- 📅 **Reading plans** — Track daily reading progress

## Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 14, TypeScript |
| Backend | FastAPI (Python 3.12), SQLAlchemy 2.0 |
| Database | PostgreSQL 16 (via asyncpg) |
| Container | Docker Compose |
| CI/CD | Jenkins |

## Quick Start

```bash
# Clone
git clone https://github.com/Armin-Grobbelaar/MoreLikeJesus.git
cd MoreLikeJesus

# Start backend and frontend using the existing postgres_container (on external `postgres` network)
docker compose up -d

# Watch seeding progress
docker logs -f morelikejesus-backend
```

## Access

| Service | URL |
|---|---|
| Frontend | http://localhost:3110 |
| Backend API | http://localhost:8100 |
| API Docs (Swagger) | http://localhost:8100/docs |
| Interlinear & Translator | http://localhost:3110/interlinear |
| Genesis 1 (Hebrew → English) | http://localhost:3110/interlinear/Genesis/1 |
| John 1 (Greek → English) | http://localhost:3110/interlinear/John/1 |

## Running Tests

```bash
# Backend
cd backend
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r tests/requirements-test.txt
pytest

# Frontend
cd frontend
npm install && npm run lint
```

## Data Sources

- **Bible translations**: [scrollmapper/bible_databases](https://github.com/scrollmapper/bible_databases) (Public Domain)
- **Interlinear Hebrew/Greek**: [STEPBible/STEPBible-Data](https://github.com/STEPBible/STEPBible-Data) (CC BY 4.0 — Attribution: STEPBible.org / Tyndale House Cambridge)

## License

MIT
