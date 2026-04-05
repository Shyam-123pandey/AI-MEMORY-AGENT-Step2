from datetime import datetime, timezone
from math import exp
from app.core.config import get_settings


class MemoryScore:
    @staticmethod
    def compute(similarity: float, created_at: datetime | None, importance: float = 0.5) -> float:
        settings = get_settings()
        recency_score = 0.5
        if created_at:
            now = datetime.now(timezone.utc)
            delta_days = max((now - created_at).total_seconds() / 86400, 0)
            half_life = max(settings.recency_half_life_days, 1)
            recency_score = exp(-0.693 * delta_days / half_life)
        return round((0.65 * similarity) + (0.2 * recency_score) + (0.15 * importance), 5)
