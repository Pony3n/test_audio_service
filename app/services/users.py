import uuid

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.users import UserCreate


async def create_user(payload: UserCreate, session: AsyncSession) -> dict:
    token = str(uuid.uuid4())
    user = User(name=payload.name, token=token)
    session.add(user)

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Пользователь с именем '{payload.name}' уже существует",
        )

    await session.refresh(user)
    return {"user_id": user.id, "token": user.token}
