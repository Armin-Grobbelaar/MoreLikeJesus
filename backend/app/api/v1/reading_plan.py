from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
from datetime import date, timedelta
from app.models.database import ReadingProgress, get_db
from app.services.bible_data import BOOKS

router = APIRouter(prefix="/reading-plan", tags=["reading-plan"])

# Flat chronological plan: every book, every chapter in order
CHRONO_PLAN = [
    {"day": i + 1, "book": b["name"], "chapter": c + 1}
    for i, (b, c) in enumerate(
        (b, c) for b in BOOKS for c in range(b["chapters"])
    )
]


class CompleteEntry(BaseModel):
    book: str
    chapter: int
    plan_id: str = "chronological"


@router.get("/today")
async def get_today(db: AsyncSession = Depends(get_db)):
    today = date.today()

    # Streak calculation
    streak = 0
    check_date = today
    while True:
        day_result = await db.execute(
            select(ReadingProgress).where(ReadingProgress.completed_date == check_date)
        )
        if not day_result.scalars().first():
            break
        streak += 1
        check_date -= timedelta(days=1)

    total_result = await db.execute(select(func.count()).select_from(ReadingProgress))
    total = total_result.scalar() or 0

    today_result = await db.execute(
        select(ReadingProgress).where(ReadingProgress.completed_date == today)
    )
    completed_today = len(today_result.scalars().all())

    # Build completed set
    all_done = await db.execute(select(ReadingProgress))
    completed_refs = {(p.book, p.chapter) for p in all_done.scalars().all()}

    next_reading = next(
        (e for e in CHRONO_PLAN if (e["book"], e["chapter"]) not in completed_refs),
        None
    )

    return {
        "today": str(today),
        "completed_today": completed_today,
        "streak_days": streak,
        "total_chapters_read": total,
        "next_reading": next_reading,
        "total_chapters": len(CHRONO_PLAN),
        "percent_complete": round((total / len(CHRONO_PLAN)) * 100, 1),
    }


@router.post("/complete")
async def mark_complete(data: CompleteEntry, db: AsyncSession = Depends(get_db)):
    entry = ReadingProgress(
        book=data.book,
        chapter=data.chapter,
        completed_date=date.today(),
        plan_id=data.plan_id,
    )
    db.add(entry)
    await db.commit()
    return {"message": "Marked complete"}
