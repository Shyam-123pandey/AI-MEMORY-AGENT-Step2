from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.routes.chat import router as chat_router
from app.api.routes.health import router as health_router
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.db.mongo import mongo_manager
from app.db.qdrant import qdrant_manager


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    setup_logging(settings.debug)
    await mongo_manager.connect()
    await qdrant_manager.connect()
    yield
    await mongo_manager.disconnect()
    await qdrant_manager.disconnect()


settings = get_settings()
app = FastAPI(title=settings.app_name, version=settings.app_version, lifespan=lifespan)
app.include_router(health_router)
app.include_router(chat_router, prefix=settings.api_prefix)
