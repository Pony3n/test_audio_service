import uuid
from typing import AsyncGenerator

from fastapi import Depends, HTTPException, Request, Response, UploadFile
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import async_session_factory


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        yield session


async def rate_limit_upload(
    token: str, request: Request, response: Response, redis: Redis
) -> None:

    key = f"rl:upload:{token}:{request.client.host}"
    limit = settings.UPLOAD_RATE_LIMIT
    window = settings.UPLOAD_WINDOW_SEC
    current = await redis.incr(key)
    if current == 1:
        await redis.expire(key, window)
    ttl = await redis.ttl(key)

    response.headers["X-RateLimit-Limit"] = str(limit)
    response.headers["X-RateLimit-Remaining"] = str(max(0, limit - current))
    response.headers["X-RateLimit-Reset"] = str(ttl if ttl > 0 else 0)
    if current > limit:
        raise HTTPException(
            status_code=429, detail="Превышен лимит запросов. Повторите позже."
        )


def validate_wav_upload(file: UploadFile) -> None:

    allowed = {"audio/wav", "audio/wave", "audio/x-wav"}
    if (file.content_type or "").lower() not in allowed:
        raise HTTPException(
            status_code=415, detail="Поддерживается только WAV (audio/wav)."
        )
    if not (file.filename or "").lower().endswith(".wav"):
        raise HTTPException(status_code=415, detail="Файл должен иметь расширение .wav")
