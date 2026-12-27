import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Text, DateTime, Date, SmallInteger, UniqueConstraint, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.core.config import get_settings

settings = get_settings()

engine = create_async_engine(settings.DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Note(Base):
    __tablename__ = "notes"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    book = Column(String(100), nullable=False)
    chapter = Column(Integer, nullable=False)
    verse = Column(Integer, nullable=True)
    content = Column(Text, nullable=False)
    translation = Column(String(20), default="KJV")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Highlight(Base):
    __tablename__ = "highlights"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    book = Column(String(100), nullable=False)
    chapter = Column(Integer, nullable=False)
    verse = Column(Integer, nullable=False)
    color = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Bookmark(Base):
    __tablename__ = "bookmarks"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    book = Column(String(100), nullable=False)
    chapter = Column(Integer, nullable=False)
    verse = Column(Integer, nullable=True)
    label = Column(String(200), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class ReadingProgress(Base):
    __tablename__ = "reading_progress"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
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


class BibleText(Base):
    """Verse-level Bible text for local PostgreSQL translations."""
    __tablename__ = "bible_text"
    id = Column(Integer, primary_key=True, autoincrement=True)
    translation_code = Column(String(30), nullable=False)
    book_number = Column(Integer, nullable=False)
    chapter = Column(Integer, nullable=False)
    verse = Column(Integer, nullable=False)
    text = Column(Text, nullable=False)

    __table_args__ = (
        UniqueConstraint("translation_code", "book_number", "chapter", "verse", name="uq_bible_text_ref"),
        Index("ix_bible_text_lookup", "translation_code", "book_number", "chapter"),
    )


class InterlinearWord(Base):
    """One row per original-language word from STEPBible TAHOT/TAGNT (CC BY 4.0)."""
    __tablename__ = "interlinear_word"
    id = Column(Integer, primary_key=True, autoincrement=True)
    testament = Column(String(2), nullable=False)
    book_number = Column(SmallInteger, nullable=False)
    chapter = Column(SmallInteger, nullable=False)
    verse = Column(SmallInteger, nullable=False)
    word_num = Column(SmallInteger, nullable=False)
    original = Column(Text, nullable=False)
    translit = Column(Text, nullable=True)
    strongs = Column(String(64), nullable=True)
    grammar_code = Column(Text, nullable=True)
    grammar_en = Column(Text, nullable=True)
    gloss_en = Column(Text, nullable=True)
    gloss_af = Column(Text, nullable=True)
    gloss_de = Column(Text, nullable=True)
    gloss_fr = Column(Text, nullable=True)
    gloss_nl = Column(Text, nullable=True)
    lemma = Column(Text, nullable=True)

    __table_args__ = (
        UniqueConstraint("testament", "book_number", "chapter", "verse", "word_num", name="uq_interlinear_word_ref"),
        Index("ix_interlinear_ref", "book_number", "chapter", "verse"),
        Index("ix_interlinear_strongs", "strongs"),
    )


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
