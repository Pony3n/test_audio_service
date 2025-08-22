import os
import uuid
from pathlib import Path
from typing import Tuple
from urllib.parse import urljoin

from fastapi import HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.records import Records
from app.services.audio import convert_wav_to_mp3

CHUNK_SIZE = 1024 * 1024  # 1MB


async def _save_stream_to_tmp(file: UploadFile) -> Path:
    tmp_dir = Path(settings.MEDIA_ROOT) / "tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    tmp_path = tmp_dir / f"{uuid.uuid4()}.wav"
    written = 0
    try:
        with open(tmp_path, "wb") as out:
            while True:
                chunk = await file.read(CHUNK_SIZE)
                if not chunk:
                    break
                written += len(chunk)
                if written > settings.UPLOAD_MAX_BYTES:
                    raise HTTPException(
                        status_code=413,
                        detail="Файл превышает допустимый размер (1 ГБ).",
                    )
                out.write(chunk)
        return tmp_path
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


async def handle_upload_and_convert(
    user_id, file: UploadFile, session: AsyncSession, token: str
) -> Tuple[Records, str]:
    tmp_wav = await _save_stream_to_tmp(file)

    record_id = uuid.uuid4()
    user_dir = Path(settings.MEDIA_ROOT) / str(user_id)
    user_dir.mkdir(parents=True, exist_ok=True)
    mp3_path = user_dir / f"{record_id}.mp3"
    try:
        await convert_wav_to_mp3(tmp_wav, mp3_path)
    finally:
        try:
            os.remove(tmp_wav)
        except FileNotFoundError:
            pass

    rec = Records(
        id=record_id, user_id=user_id, mp3_path=str(mp3_path), status="converted"
    )
    session.add(rec)
    await session.commit()
    download_url = urljoin(
        str(settings.SERVICE_BASE_URL),
        f"/record?id={str(record_id)}&user_id={str(user_id)}&token={token}",
    )
    return rec, download_url


async def get_record_path(record_id, user_id, session: AsyncSession) -> Path:
    res = await session.execute(select(Records).where(Records.id == record_id))
    rec = res.scalar_one_or_none()
    if not rec or rec.user_id != user_id:
        raise HTTPException(status_code=404, detail="Запись не найдена.")
    if rec.user_id != user_id:
        raise HTTPException(status_code=403, detail="Запись не доступна.")
    p = Path(rec.mp3_path)
    if not p.exists():
        raise HTTPException(status_code=410, detail="Файл недоступен.")
    return p
