from datetime import datetime, timezone
from typing import Any
from pydantic import BaseModel, Field


class ChatSummaryDocument(BaseModel):
    user_id: str
    chat_id: str
    summary_text: str
    topics: list[str] = Field(default_factory=list)
    message_count: int = 0
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: dict[str, Any] = Field(default_factory=dict)
