from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routers.health import router as health_router
from app.api.routers.records import router as records_router
from app.api.routers.users import router as users_router
from app.core.config import ensure_media_root, settings
from app.core.logging import setup_logging
from app.core.redis import close_redis, init_redis
from app.exceptions import register_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup
    setup_logging()
    register_exception_handlers(app)
    ensure_media_root()
    await init_redis(settings.REDIS_URL)
    yield
    # shutdown
    await close_redis()


app = FastAPI(title="audio_service", version="0.1.0", lifespan=lifespan)


app.include_router(health_router)
app.include_router(users_router)
app.include_router(records_router)
