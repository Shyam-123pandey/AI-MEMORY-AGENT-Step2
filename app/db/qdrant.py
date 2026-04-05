from qdrant_client import AsyncQdrantClient
from qdrant_client.http import models
from app.core.config import get_settings


class QdrantManager:
    def __init__(self) -> None:
        self.client: AsyncQdrantClient | None = None

    async def connect(self) -> None:
        settings = get_settings()
        self.client = AsyncQdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)
        await self._ensure_collections()

    async def disconnect(self) -> None:
        if self.client:
            await self.client.close()

    async def _ensure_collections(self) -> None:
        assert self.client is not None
        settings = get_settings()
        collections = [
            settings.qdrant_collection_messages,
            settings.qdrant_collection_summaries,
        ]
        for name in collections:
            exists = await self.client.collection_exists(collection_name=name)
            if not exists:
                await self.client.create_collection(
                    collection_name=name,
                    vectors_config=models.VectorParams(
                        size=settings.embedding_dimension,
                        distance=models.Distance.COSINE,
                    ),
                )


qdrant_manager = QdrantManager()


def get_qdrant_client() -> AsyncQdrantClient:
    if qdrant_manager.client is None:
        raise RuntimeError("Qdrant is not connected")
    return qdrant_manager.client
