import shutil

from fastapi import APIRouter
from sqlalchemy import text

from app.core.redis import get_redis
from app.db.session import async_session_factory

router = APIRouter(tags=["health"])


@router.get("/health/live")
async def health_live():
    return {"status": "ok"}


@router.get("/health/ready")
async def health_ready():
    async with async_session_factory() as s:
        await s.execute(text("SELECT 1"))
    redis = await get_redis()
    await redis.ping()
    assert shutil.which("ffmpeg"), "ffmpeg not found"
    return {"status": "ready"}
