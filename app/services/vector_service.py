from uuid import uuid4
from qdrant_client.http import models
from app.core.config import get_settings
from app.db.qdrant import get_qdrant_client


class VectorService:
    async def insert_embedding(self, *, collection: str, vector: list[float], payload: dict, point_id: str | None = None) -> str:
        client = get_qdrant_client()
        pid = point_id or str(uuid4())
        await client.upsert(
            collection_name=collection,
            points=[models.PointStruct(id=pid, vector=vector, payload=payload)],
        )
        return pid

    async def search_similar(self, *, collection: str, vector: list[float], limit: int, user_id: str) -> list[models.ScoredPoint]:
        client = get_qdrant_client()
        query_filter = models.Filter(
            must=[models.FieldCondition(key="user_id", match=models.MatchValue(value=user_id))]
        )
        return await client.query_points(
            collection_name=collection,
            query=vector,
            query_filter=query_filter,
            limit=limit,
        )


vector_service = VectorService()
