"""ESV API client — respects Crossway license:
- Max 490 verses cached locally (under 500-verse limit)
- Rate limits enforced: 60/min, 1000/hr
- Always includes copyright notice
"""
import asyncio
import httpx
from datetime import datetime, timedelta
from collections import deque
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.config import get_settings
from app.models.database import ESVCache

ESV_API_BASE = "https://api.esv.org/v3/passage/text/"
ESV_COPYRIGHT = (
    "Scripture quotations are from the ESV\u00ae Bible (The Holy Bible, English Standard Version\u00ae), "
    "\u00a9 2001 by Crossway, a publishing ministry of Good News Publishers. "
    "Used by permission. All rights reserved."
)

_request_timestamps: deque = deque()
_rate_lock = asyncio.Lock()


async def _check_rate_limit():
    async with _rate_lock:
        now = datetime.utcnow()
        while _request_timestamps and _request_timestamps[0] < now - timedelta(hours=1):
            _request_timestamps.popleft()
        one_minute_ago = now - timedelta(minutes=1)
        recent = sum(1 for t in _request_timestamps if t > one_minute_ago)
        if recent >= 60:
            raise Exception("ESV rate limit: 60 req/min exceeded")
        if len(_request_timestamps) >= 1000:
            raise Exception("ESV rate limit: 1000 req/hr exceeded")
        _request_timestamps.append(now)


async def get_esv_passage(reference: str, db: AsyncSession,
                           include_headings: bool = True,
                           include_verse_numbers: bool = True) -> dict:
    settings = get_settings()
    cache_key = f"{reference}|{include_headings}|{include_verse_numbers}"

    result = await db.execute(select(ESVCache).where(ESVCache.verse_ref == cache_key))
    cached = result.scalar_one_or_none()
    if cached:
        return {"text": cached.content, "copyright": cached.copyright_notice or ESV_COPYRIGHT, "source": "cache"}

    count_result = await db.execute(select(func.count()).select_from(ESVCache))
    cached_count = count_result.scalar() or 0
    if cached_count >= settings.ESV_CACHE_MAX_VERSES:
        oldest = await db.execute(select(ESVCache).order_by(ESVCache.cached_at).limit(1))
        oldest_row = oldest.scalar_one_or_none()
        if oldest_row:
            await db.delete(oldest_row)

    await _check_rate_limit()

    headers = {"Authorization": settings.ESV_API_KEY}
    params = {
        "q": reference,
        "include-headings": str(include_headings).lower(),
        "include-verse-numbers": str(include_verse_numbers).lower(),
        "include-footnotes": "false",
        "include-short-copyright": "true",
        "include-passage-references": "false",
    }

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(ESV_API_BASE, headers=headers, params=params)
        resp.raise_for_status()
        data = resp.json()

    passages = data.get("passages", [])
    text = "\n".join(passages) if passages else ""
    copyright_text = data.get("copyright", ESV_COPYRIGHT)

    cache_entry = ESVCache(verse_ref=cache_key, content=text, copyright_notice=copyright_text)
    db.add(cache_entry)
    await db.commit()

    return {"text": text, "copyright": copyright_text, "source": "api"}
