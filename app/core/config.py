from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Memory Agent"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = True
    api_prefix: str = "/api/v1"

    mongodb_uri: str = Field(default="mongodb://mongo:27017")
    mongodb_db_name: str = Field(default="ai_memory_agent")

    qdrant_url: str = Field(default="http://qdrant:6333")
    qdrant_api_key: str | None = None
    qdrant_collection_messages: str = "message_memories"
    qdrant_collection_summaries: str = "chat_summaries"
    embedding_dimension: int = 1536

    llm_provider: str = "openai"
    openai_api_key: str | None = None
    openai_chat_model: str = "gpt-4.1-mini"
    openai_embedding_model: str = "text-embedding-3-small"

    max_context_items: int = 8
    max_message_search_k: int = 12
    max_summary_search_k: int = 6
    max_prompt_context_chars: int = 7000
    summary_trigger_message_count: int = 6
    recency_half_life_days: int = 30

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
