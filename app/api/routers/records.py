import uuid

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    Query,
    Request,
    Response,
    UploadFile,
    status,
)
from fastapi.responses import FileResponse
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.redis import get_redis
from app.dependencies import get_db, rate_limit_upload, validate_wav_upload
from app.schemas.records import RecordOut
from app.services import auth as auth_service
from app.services import records as records_service

router = APIRouter(tags=["records"])


@router.post(
    "/records",
    summary="Загрузить WAV и получить MP3",
    description=(
        "Принимает WAV-файл, валидирует формат и размер, синхронно конвертирует в MP3, "
        "сохраняет результат и возвращает ссылку для скачивания. Есть rate limiting по токену и IP."
    ),
    status_code=status.HTTP_201_CREATED,
    response_model=RecordOut,
)
async def upload_record(
    request: Request,
    response: Response,
    user_id: uuid.UUID = Form(
        ..., description="UUID пользователя, которому принадлежит запись"
    ),
    token: str = Form(..., description="UUID-строка токена пользователя"),
    file: UploadFile = File(
        ...,
        description="WAV-файл (audio/wav), максимум 1 ГБ",
        media_type="audio/wav",
    ),
    session: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    await rate_limit_upload(token, request, response, redis)

    validate_wav_upload(file)

    await auth_service.ensure_user(user_id, token, session, redis)

    rec, download_url = await records_service.handle_upload_and_convert(
        user_id, file, session, token
    )
    return RecordOut(record_id=rec.id, download_url=download_url)


@router.get(
    "/record",
    summary="Скачать MP3 по идентификатору записи",
    description=(
        "Возвращает MP3-файл, если запись существует и принадлежит пользователю. "
        "Аутентификация — параметрами `user` и `token`."
    ),
    status_code=status.HTTP_200_OK,
)
async def get_record(
    id: uuid.UUID = Query(..., description="UUID записи (record_id)"),
    user_id: uuid.UUID = Query(..., description="UUID пользователя-владельца"),
    token: str = Query(..., description="UUID-строка токена пользователя"),
    session: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):

    await auth_service.ensure_user(user_id, token, session, redis)

    path = await records_service.get_record_path(id, user_id, session)
    return FileResponse(path=path, media_type="audio/mpeg", filename=f"{id}.mp3")
