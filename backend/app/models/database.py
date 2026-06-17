import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Text, DateTime, Date, Boolean, SmallInteger
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.core.config import get_settings

settings = get_settings()

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    pool_recycle=3600,  # Recycle connections after 1 hour (MariaDB drops idle connections)
    pool_pre_ping=True,  # Verify connection is alive before use
)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Note(Base):
    __tablename__ = "notes"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    book = Column(String(100), nullable=False)
    chapter = Column(Integer, nullable=False)
    verse = Column(Integer, nullable=True)
    content = Column(Text, nullable=False)
    translation = Column(String(20), default="KJV")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Highlight(Base):
    __tablename__ = "highlights"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    book = Column(String(100), nullable=False)
    chapter = Column(Integer, nullable=False)
    verse = Column(Integer, nullable=False)
    color = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Bookmark(Base):
    __tablename__ = "bookmarks"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    book = Column(String(100), nullable=False)
    chapter = Column(Integer, nullable=False)
    verse = Column(Integer, nullable=True)
    label = Column(String(200), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class ReadingProgress(Base):
    __tablename__ = "reading_progress"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    book = Column(String(100), nullable=False)
    chapter = Column(Integer, nullable=False)
    completed_date = Column(Date, nullable=False)
    plan_id = Column(String(50), nullable=True)


class ESVCache(Base):
    __tablename__ = "esv_cache"
    verse_ref = Column(String(200), primary_key=True)
    content = Column(Text, nullable=False)
    copyright_notice = Column(Text, nullable=True)
    cached_at = Column(DateTime, default=datetime.utcnow)


class InterlinearWord(Base):
    """One row per original-language word from STEPBible TAHOT/TAGNT (CC BY 4.0)."""
    __tablename__ = "interlinear_word"
    id = Column(Integer, primary_key=True, autoincrement=True)
    testament = Column(String(2), nullable=False)   # OT | NT
    book_number = Column(SmallInteger, nullable=False)
    chapter = Column(SmallInteger, nullable=False)
    verse = Column(SmallInteger, nullable=False)
    word_num = Column(SmallInteger, nullable=False)
    original = Column(Text, nullable=False)          # Hebrew/Greek script
    translit = Column(Text, nullable=True)           # Romanized
    strongs = Column(String(12), nullable=True)      # e.g. H1254A
    grammar_code = Column(Text, nullable=True)       # Raw morphology code
    grammar_en = Column(Text, nullable=True)         # Decoded English description
    gloss_en = Column(Text, nullable=True)           # English word gloss
    gloss_af = Column(Text, nullable=True)           # Afrikaans
    gloss_de = Column(Text, nullable=True)           # German
    gloss_fr = Column(Text, nullable=True)           # French
    gloss_nl = Column(Text, nullable=True)           # Dutch
    lemma = Column(Text, nullable=True)              # Dictionary form


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
