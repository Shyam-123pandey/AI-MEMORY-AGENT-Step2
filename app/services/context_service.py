from app.core.config import get_settings
from app.schemas.chat import MemoryItem


class ContextService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def reconstruct_context(self, memories: list[MemoryItem]) -> str:
        if not memories:
            return "No relevant past memory found."

        summaries = [m for m in memories if m.memory_type == "summary"]
        messages = [m for m in memories if m.memory_type == "message"]

        parts: list[str] = []
        if summaries:
            parts.append("User background and prior context:")
            for idx, item in enumerate(summaries, start=1):
                parts.append(f"{idx}. [Chat {item.source_chat_id}] {item.text}")

        if messages:
            parts.append("Relevant past messages:")
            for idx, item in enumerate(messages, start=1):
                parts.append(f"{idx}. [Chat {item.source_chat_id}] {item.text}")

        context = "\n".join(parts)
        return context[: self.settings.max_prompt_context_chars]


context_service = ContextService()
