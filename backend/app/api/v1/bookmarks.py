import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.models.database import Bookmark, get_db

router = APIRouter(prefix="/bookmarks", tags=["bookmarks"])


class BookmarkCreate(BaseModel):
    book: str
    chapter: int
    verse: Optional[int] = None
    label: Optional[str] = None


@router.get("")
async def list_bookmarks(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Bookmark).order_by(Bookmark.created_at.desc()))
    return [{"id": str(b.id), "book": b.book, "chapter": b.chapter, "verse": b.verse,
             "label": b.label, "created_at": b.created_at.isoformat() if b.created_at else None}
            for b in result.scalars().all()]


@router.post("", status_code=201)
async def create_bookmark(data: BookmarkCreate, db: AsyncSession = Depends(get_db)):
    bookmark = Bookmark(**data.model_dump())
    db.add(bookmark)
    await db.commit()
    await db.refresh(bookmark)
    return {"id": str(bookmark.id), "message": "Created"}


@router.delete("/{bookmark_id}")
async def delete_bookmark(bookmark_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Bookmark).where(Bookmark.id == uuid.UUID(bookmark_id)))
    b = result.scalar_one_or_none()
    if not b:
        raise HTTPException(status_code=404, detail="Bookmark not found")
    await db.delete(b)
    await db.commit()
    return {"message": "Deleted"}
