import json
from openai import AsyncOpenAI
from app.core.config import get_settings


class LLMService:
    def __init__(self) -> None:
        settings = get_settings()
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.settings = settings

    async def create_embedding(self, text: str) -> list[float]:
        response = await self.client.embeddings.create(
            model=self.settings.openai_embedding_model,
            input=text,
        )
        return response.data[0].embedding

    async def generate_response(self, prompt: str) -> str:
        response = await self.client.responses.create(
            model=self.settings.openai_chat_model,
            input=prompt,
            temperature=0.4,
        )
        return response.output_text.strip()

    async def generate_summary(self, conversation_text: str) -> tuple[str, list[str]]:
        prompt = (
            "Summarize the following conversation for long-term memory. "
            "Return strict JSON with keys summary and topics. Topics must be a short string list.\n\n"
            f"Conversation:\n{conversation_text}"
        )
        response = await self.client.responses.create(
            model=self.settings.openai_chat_model,
            input=prompt,
            temperature=0.2,
        )
        text = response.output_text.strip()
        try:
            parsed = json.loads(text)
            return parsed.get("summary", ""), parsed.get("topics", [])
        except json.JSONDecodeError:
            return text, []
