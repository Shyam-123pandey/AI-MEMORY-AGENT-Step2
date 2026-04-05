from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.core.config import get_settings


class MongoManager:
    def __init__(self) -> None:
        self.client: AsyncIOMotorClient | None = None
        self.db: AsyncIOMotorDatabase | None = None

    async def connect(self) -> None:
        settings = get_settings()
        self.client = AsyncIOMotorClient(settings.mongodb_uri)
        self.db = self.client[settings.mongodb_db_name]
        await self._create_indexes()

    async def disconnect(self) -> None:
        if self.client:
            self.client.close()

    async def _create_indexes(self) -> None:
        assert self.db is not None
        await self.db.messages.create_index([("user_id", 1), ("chat_id", 1), ("created_at", -1)])
        await self.db.messages.create_index([("user_id", 1), ("created_at", -1)])
        await self.db.chat_summaries.create_index([("user_id", 1), ("chat_id", 1)], unique=True)


mongo_manager = MongoManager()


def get_database() -> AsyncIOMotorDatabase:
    if mongo_manager.db is None:
        raise RuntimeError("MongoDB is not connected")
    return mongo_manager.db
