import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.models.user import User
from app.schemas.users import UserCreate, UserOut
from app.services.users import create_user as create_user_service

router = APIRouter(tags=["users"])


@router.post(
    "/users",
    summary="Создать пользователя и выдать токен",
    description="Создаёт пользователя по имени и возвращает его `user_id` и `token`.",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(payload: UserCreate, session: AsyncSession = Depends(get_db)):
    return await create_user_service(payload, session)
