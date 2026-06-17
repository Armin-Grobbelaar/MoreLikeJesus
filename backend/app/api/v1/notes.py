import uuid
from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from pydantic import BaseModel
from app.models.database import Note, get_db

router = APIRouter(prefix="/notes", tags=["notes"])


class NoteCreate(BaseModel):
    book: str
    chapter: int
    verse: Optional[int] = None
    content: str
    translation: str = "KJV"


class NoteUpdate(BaseModel):
    content: str


def _serialize(n: Note) -> dict:
    return {
        "id": str(n.id), "book": n.book, "chapter": n.chapter,
        "verse": n.verse, "content": n.content, "translation": n.translation,
        "created_at": n.created_at.isoformat() if n.created_at else None,
        "updated_at": n.updated_at.isoformat() if n.updated_at else None,
    }


@router.get("")
async def list_notes(book: Optional[str] = None, chapter: Optional[int] = None,
                      verse: Optional[int] = None, db: AsyncSession = Depends(get_db)):
    query = select(Note)
    conds = []
    if book:
        conds.append(Note.book == book)
    if chapter:
        conds.append(Note.chapter == chapter)
    if verse is not None:
        conds.append(Note.verse == verse)
    if conds:
        query = query.where(and_(*conds))
    query = query.order_by(Note.created_at.desc())
    result = await db.execute(query)
    return [_serialize(n) for n in result.scalars().all()]


@router.post("", status_code=201)
async def create_note(data: NoteCreate, db: AsyncSession = Depends(get_db)):
    note = Note(**data.model_dump())
    db.add(note)
    await db.commit()
    await db.refresh(note)
    return _serialize(note)


@router.put("/{note_id}")
async def update_note(note_id: str, data: NoteUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Note).where(Note.id == uuid.UUID(note_id)))
    note = result.scalar_one_or_none()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    note.content = data.content
    note.updated_at = datetime.utcnow()
    await db.commit()
    return {"message": "Updated"}


@router.delete("/{note_id}")
async def delete_note(note_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Note).where(Note.id == uuid.UUID(note_id)))
    note = result.scalar_one_or_none()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    await db.delete(note)
    await db.commit()
    return {"message": "Deleted"}
