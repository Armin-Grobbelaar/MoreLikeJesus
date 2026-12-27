#!/bin/bash
set -e

echo "╔══════════════════════════════════════╗"
echo "║  MoreLikeJesus Backend — Starting up ║"
echo "╚══════════════════════════════════════╝"

# 1. Create database tables
echo "[entrypoint] Creating tables..."
python -c "
import asyncio
from app.models.database import create_tables
asyncio.run(create_tables())
print('[entrypoint] Tables ready.')
"

# 2. Seed Bible translations (idempotent)
echo "[entrypoint] Seeding Bible translations..."
python -m app.scripts.seed_bibles

# 3. Seed interlinear data (idempotent, downloads STEPBible CC BY 4.0)
echo "[entrypoint] Seeding interlinear word data (STEPBible CC BY 4.0)..."
python -m app.scripts.seed_interlinear

echo "[entrypoint] ✓ All seeding complete. Starting server..."
exec uvicorn app.main:app \
  --host 0.0.0.0 \
  --port 8100 \
  --workers "${UVICORN_WORKERS:-1}" \
  --log-level "${LOG_LEVEL:-info}"
