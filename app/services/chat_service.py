from app.models.message import MessageDocument
from app.schemas.chat import ChatResponse
from app.services.context_service import context_service
from app.services.llm_service import LLMService
from app.services.memory_service import memory_service
from app.services.message_service import message_service
from app.services.prompt_service import prompt_service


class ChatService:
    def __init__(self) -> None:
        self.llm_service = LLMService()

    async def handle_chat(self, *, user_id: str, chat_id: str, message: str) -> ChatResponse:
        user_message_id = await message_service.store_message(
            MessageDocument(user_id=user_id, chat_id=chat_id, role="user", content=message)
        )
        await memory_service.store_message_memory(
            user_id=user_id,
            chat_id=chat_id,
            role="user",
            content=message,
            message_id=user_message_id,
        )

        memories = await memory_service.retrieve_relevant_memory(
            user_id=user_id,
            current_chat_id=chat_id,
            query=message,
        )
        context = context_service.reconstruct_context(memories)
        prompt = prompt_service.build_prompt(reconstructed_context=context, current_query=message)
        answer = await self.llm_service.generate_response(prompt)

        assistant_message_id = await message_service.store_message(
            MessageDocument(user_id=user_id, chat_id=chat_id, role="assistant", content=answer)
        )
        await memory_service.store_message_memory(
            user_id=user_id,
            chat_id=chat_id,
            role="assistant",
            content=answer,
            message_id=assistant_message_id,
        )

        summary_updated = await memory_service.maybe_update_chat_summary(user_id=user_id, chat_id=chat_id)
        return ChatResponse(response=answer, used_memories=memories, summary_updated=summary_updated)


chat_service = ChatService()
