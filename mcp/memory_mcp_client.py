from typing import Any, Dict, List

from .client_base import MCPClient
from memory.long_term_store import LongTermMemoryStore
from memory.short_term import ShortTermMemory


class MemoryMCPClient(MCPClient):
    """将本地记忆实现包装成 MCP 风格接口，便于与 Agent 解耦。"""

    def __init__(self, short_mem: ShortTermMemory, long_mem: LongTermMemoryStore) -> None:
        self.short_mem = short_mem
        self.long_mem = long_mem

    def invoke(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        if method == "memory.query":
            user_id: str = params["user_id"]
            role: str = params.get("role", "")
            topics: List[str] = params.get("topics", [])
            items = self.long_mem.query_weak_points(user_id=user_id, role=role, topics=topics)
            return {"items": items}
        if method == "memory.upsert_weak_point":
            self.long_mem.upsert_weak_point(**params)
            return {"ok": True}
        if method == "memory.expire":
            self.long_mem.expire_weak_points()
            return {"ok": True}
        raise ValueError(f"Unsupported memory MCP method: {method}")

