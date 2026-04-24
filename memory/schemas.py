from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional


@dataclass
class WeakPoint:
    user_id: str
    topic: str
    related_tags: List[str]
    severity: int
    hit_count: int
    created_at: datetime
    expire_at: Optional[datetime]

