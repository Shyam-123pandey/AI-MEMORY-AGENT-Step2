from datetime import datetime, timezone
from app.db.mongo import get_database
from app.models.summary import ChatSummaryDocument


class SummaryService:
    async def upsert_summary(self, payload: ChatSummaryDocument) -> None:
        db = get_database()
        data = payload.model_dump()
        data["updated_at"] = datetime.now(timezone.utc)
        await db.chat_summaries.update_one(
            {"user_id": payload.user_id, "chat_id": payload.chat_id},
            {"$set": data},
            upsert=True,
        )

    async def get_summary(self, user_id: str, chat_id: str) -> dict | None:
        db = get_database()
        return await db.chat_summaries.find_one({"user_id": user_id, "chat_id": chat_id})


summary_service = SummaryService()
