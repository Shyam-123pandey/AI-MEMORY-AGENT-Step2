from datetime import datetime
from app.core.config import get_settings
from app.schemas.chat import MemoryItem
from app.services.llm_service import LLMService
from app.services.message_service import message_service
from app.services.summary_service import summary_service
from app.services.vector_service import vector_service
from app.utils.filters import is_meaningful_message
from app.utils.scoring import MemoryScore


class MemoryService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.llm_service = LLMService()

    async def store_message_memory(self, *, user_id: str, chat_id: str, role: str, content: str, message_id: str) -> None:
        if not is_meaningful_message(content):
            return
        embedding = await self.llm_service.create_embedding(content)
        await vector_service.insert_embedding(
            collection=self.settings.qdrant_collection_messages,
            vector=embedding,
            point_id=message_id,
            payload={
                "user_id": user_id,
                "chat_id": chat_id,
                "message_id": message_id,
                "role": role,
                "content": content,
            },
        )

    async def retrieve_relevant_memory(self, *, user_id: str, current_chat_id: str, query: str) -> list[MemoryItem]:
        query_vector = await self.llm_service.create_embedding(query)
        summary_hits = await vector_service.search_similar(
            collection=self.settings.qdrant_collection_summaries,
            vector=query_vector,
            limit=self.settings.max_summary_search_k,
            user_id=user_id,
        )
        message_hits = await vector_service.search_similar(
            collection=self.settings.qdrant_collection_messages,
            vector=query_vector,
            limit=self.settings.max_message_search_k,
            user_id=user_id,
        )

        memories: list[MemoryItem] = []
        seen: set[str] = set()

        for hit in summary_hits.points:
            payload = hit.payload or {}
            chat_id = payload.get("chat_id", "")
            if chat_id == current_chat_id:
                continue
            text = payload.get("summary_text", "")
            key = f"summary:{chat_id}:{text[:80]}"
            if text and key not in seen:
                memories.append(MemoryItem(
                    memory_type="summary",
                    text=text,
                    score=MemoryScore.compute(hit.score or 0.0, self._parse_dt(payload.get("updated_at")), 0.8),
                    source_chat_id=chat_id,
                    created_at=self._parse_dt(payload.get("updated_at")),
                    metadata={"topics": payload.get("topics", [])},
                ))
                seen.add(key)

        for hit in message_hits.points:
            payload = hit.payload or {}
            chat_id = payload.get("chat_id", "")
            if chat_id == current_chat_id:
                continue
            text = payload.get("content", "")
            key = f"message:{chat_id}:{text[:80]}"
            if text and key not in seen:
                memories.append(MemoryItem(
                    memory_type="message",
                    text=text,
                    score=MemoryScore.compute(hit.score or 0.0, None, 0.5),
                    source_chat_id=chat_id,
                    metadata={"role": payload.get("role")},
                ))
                seen.add(key)

        memories.sort(key=lambda item: item.score, reverse=True)
        return memories[: self.settings.max_context_items]

    async def maybe_update_chat_summary(self, *, user_id: str, chat_id: str) -> bool:
        messages = await message_service.get_chat_messages(user_id=user_id, chat_id=chat_id, limit=100)
        if len(messages) < self.settings.summary_trigger_message_count:
            return False

        conversation_text = "\n".join(
            f"{msg['role']}: {msg['content']}" for msg in messages if msg.get("content")
        )
        summary_text, topics = await self.llm_service.generate_summary(conversation_text)
        if not summary_text:
            return False

        await summary_service.upsert_summary(
            payload=__import__('app.models.summary', fromlist=['ChatSummaryDocument']).ChatSummaryDocument(
                user_id=user_id,
                chat_id=chat_id,
                summary_text=summary_text,
                topics=topics,
                message_count=len(messages),
            )
        )
        summary_embedding = await self.llm_service.create_embedding(summary_text)
        await vector_service.insert_embedding(
            collection=self.settings.qdrant_collection_summaries,
            vector=summary_embedding,
            point_id=f"summary-{user_id}-{chat_id}",
            payload={
                "user_id": user_id,
                "chat_id": chat_id,
                "summary_text": summary_text,
                "topics": topics,
                "updated_at": datetime.utcnow().isoformat(),
            },
        )
        return True

    @staticmethod
    def _parse_dt(value: str | None):
        if not value:
            return None
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None


memory_service = MemoryService()
