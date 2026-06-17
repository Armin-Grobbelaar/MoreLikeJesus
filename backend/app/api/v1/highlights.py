import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from pydantic import BaseModel
from app.models.database import Highlight, get_db

router = APIRouter(prefix="/highlights", tags=["highlights"])
VALID_COLORS = {"yellow", "green", "blue", "pink", "purple", "orange"}


class HighlightCreate(BaseModel):
    book: str
    chapter: int
    verse: int
    color: str


@router.get("")
async def list_highlights(book: Optional[str] = None, chapter: Optional[int] = None,
                           db: AsyncSession = Depends(get_db)):
    query = select(Highlight)
    conds = []
    if book:
        conds.append(Highlight.book == book)
    if chapter:
        conds.append(Highlight.chapter == chapter)
    if conds:
        query = query.where(and_(*conds))
    result = await db.execute(query)
    return [{"id": str(h.id), "book": h.book, "chapter": h.chapter,
             "verse": h.verse, "color": h.color,
             "created_at": h.created_at.isoformat() if h.created_at else None}
            for h in result.scalars().all()]


@router.post("", status_code=201)
async def create_highlight(data: HighlightCreate, db: AsyncSession = Depends(get_db)):
    if data.color not in VALID_COLORS:
        raise HTTPException(status_code=400, detail=f"Invalid color. Choose from: {', '.join(VALID_COLORS)}")
    existing = await db.execute(
        select(Highlight).where(and_(Highlight.book == data.book,
                                     Highlight.chapter == data.chapter,
                                     Highlight.verse == data.verse))
    )
    ex = existing.scalar_one_or_none()
    if ex:
        ex.color = data.color
        await db.commit()
        return {"id": str(ex.id), "message": "Updated"}
    highlight = Highlight(**data.model_dump())
    db.add(highlight)
    await db.commit()
    await db.refresh(highlight)
    return {"id": str(highlight.id), "message": "Created"}


@router.delete("/{highlight_id}")
async def delete_highlight(highlight_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Highlight).where(Highlight.id == uuid.UUID(highlight_id)))
    h = result.scalar_one_or_none()
    if not h:
        raise HTTPException(status_code=404, detail="Highlight not found")
    await db.delete(h)
    await db.commit()
    return {"message": "Deleted"}
