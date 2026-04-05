from datetime import datetime
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    user_id: str = Field(..., min_length=1)
    chat_id: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)


class MemoryItem(BaseModel):
    memory_type: str
    text: str
    score: float
    source_chat_id: str
    created_at: datetime | None = None
    metadata: dict = Field(default_factory=dict)


class ChatResponse(BaseModel):
    response: str
    used_memories: list[MemoryItem]
    summary_updated: bool
