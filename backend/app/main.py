from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.models.database import create_tables
from app.api.v1 import passages, notes, highlights, bookmarks, reading_plan, interlinear
from app.services.bible_data import BOOKS, TRANSLATIONS
from app.mcp_server import mcp


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    async with mcp.session_manager.run():
        yield


app = FastAPI(
    title="MoreLikeJesus Bible API",
    description="Self-hosted PostgreSQL Bible reading & Greek/Hebrew interlinear study backend.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(passages.router, prefix="/api/v1")
app.include_router(notes.router, prefix="/api/v1")
app.include_router(highlights.router, prefix="/api/v1")
app.include_router(bookmarks.router, prefix="/api/v1")
app.include_router(reading_plan.router, prefix="/api/v1")
app.include_router(interlinear.router, prefix="/api/v1")
app.mount("/mcp", mcp.streamable_http_app())


@app.get("/health")
async def health():
    return {"status": "ok", "service": "morelikejesus-backend"}


@app.get("/api/v1/info")
async def info():
    return {
        "books_count": len(BOOKS),
        "translations_count": len(TRANSLATIONS),
        "translations": [t["id"] for t in TRANSLATIONS],
        "mcp_endpoint": "/mcp",
    }
