# Verbum Bible App

A personal Bible study application with an interlinear Hebrew/Greek viewer, 20+ translations, notes, highlights, and bookmarks.

## Features

- 📖 **Multi-translation reader** — KJV, NIV, NASB, ESV, NLT, and 15+ more translations
- 🔤 **Interlinear viewer** — Word-for-word Hebrew (OT) and Greek (NT) with:
  - Original script with vowel points / accents
  - Transliteration (romanized pronunciation)
  - English, Afrikaans, German, French, Dutch glosses
  - Full morphological analysis (verb tense, case, person, etc.)
- 📝 **Notes** — Attach study notes to any verse or chapter
- 🎨 **Highlights** — Color-code verses (yellow, green, blue, pink, purple, orange)
- 🔖 **Bookmarks** — Save and label your place
- 📅 **Reading plans** — Track daily reading progress

## Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14, TypeScript |
| Backend | FastAPI (Python 3.12), SQLAlchemy 2.0 |
| Database | MariaDB (via aiomysql) |
| Container | Docker Compose |
| CI/CD | Jenkins |

## Quick Start

```bash
# Clone
git clone git@github.com:Armin-Grobbelaar/verbum-bible-app.git
cd verbum-bible-app

# Start (backend seeds automatically on first run — takes ~10 min)
docker compose -f /home/armin/docker/bible/docker-compose.yml up -d bible-backend bible-frontend

# Watch seeding progress
docker logs -f bible-backend
```

## Access

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3110 |
| Backend API | http://localhost:8100 |
| API Docs (Swagger) | http://localhost:8100/docs |
| Interlinear | http://localhost:3110/interlinear |
| Genesis 1 | http://localhost:3110/interlinear/Genesis/1 |
| John 1 | http://localhost:3110/interlinear/John/1 |

## Running Tests

```bash
# Backend
cd backend
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r tests/requirements-test.txt
pytest

# Frontend
cd frontend
npm install && npm test
```

## CI/CD

The `Jenkinsfile` defines a pipeline with:
1. **Checkout** — Pull source
2. **Backend Tests** — `pytest` with ASGI transport (no live DB needed)
3. **Frontend Tests** — Jest smoke tests
4. **Build Docker Images** — `docker compose build`
5. **Deploy** — `docker compose up -d` + health check
6. **Push to GitHub** — Auto-commit and push (main branch only)

## Data Sources

- Bible translations: [scrollmapper/bible_databases](https://github.com/scrollmapper/bible_databases) (Public Domain)
- Interlinear Hebrew/Greek: [STEPBible/STEPBible-Data](https://github.com/STEPBible/STEPBible-Data) (CC BY 4.0 — Attribution: STEPBible.org / Tyndale House Cambridge)

## License

MIT
