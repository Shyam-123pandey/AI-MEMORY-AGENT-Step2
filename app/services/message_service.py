from bson import ObjectId
from app.db.mongo import get_database
from app.models.message import MessageDocument


class MessageService:
    async def store_message(self, payload: MessageDocument) -> str:
        db = get_database()
        result = await db.messages.insert_one(payload.model_dump())
        return str(result.inserted_id)

    async def get_messages_by_user(self, user_id: str, limit: int = 100) -> list[dict]:
        db = get_database()
        cursor = db.messages.find({"user_id": user_id}).sort("created_at", -1).limit(limit)
        return await cursor.to_list(length=limit)

    async def get_chat_messages(self, user_id: str, chat_id: str, limit: int = 50) -> list[dict]:
        db = get_database()
        cursor = db.messages.find({"user_id": user_id, "chat_id": chat_id}).sort("created_at", 1).limit(limit)
        return await cursor.to_list(length=limit)

    async def get_message_by_id(self, message_id: str) -> dict | None:
        db = get_database()
        return await db.messages.find_one({"_id": ObjectId(message_id)})


message_service = MessageService()
