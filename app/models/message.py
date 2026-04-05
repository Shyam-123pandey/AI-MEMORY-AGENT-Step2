from datetime import datetime, timezone
from typing import Any
from pydantic import BaseModel, Field


class MessageDocument(BaseModel):
    user_id: str
    chat_id: str
    role: str
    content: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: dict[str, Any] = Field(default_factory=dict)
