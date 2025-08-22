import uuid
from typing import Final

from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User

CACHE_TTL = 300  # 5 минут


async def get_user_by_token(
    token: str, session: AsyncSession, redis: Redis
) -> User | None:
    key = f"user:by_token:{token}"

    cached_id = await redis.get(key)
    if cached_id:
        try:
            user_id = uuid.UUID(cached_id.decode())
        except (ValueError, AttributeError):
            await redis.delete(key)
        else:
            return await session.get(User, user_id)

    user = await session.scalar(select(User).where(User.token == token))
    if user:
        await redis.setex(key, CACHE_TTL, str(user.id))
    return user


async def ensure_user(
    user_id: uuid.UUID, token: str, session: AsyncSession, redis: Redis
) -> User:
    user = await get_user_by_token(token, session, redis)
    if not user or user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный токен или идентификатор пользователя.",
        )
    return user
