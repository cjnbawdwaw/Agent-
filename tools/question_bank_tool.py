from pathlib import Path
from typing import Any, Dict, List

import json

from langchain.tools import tool


DATA_PATH = Path(__file__).parent / "question_bank_backend.json"


def _load_questions() -> List[Dict[str, Any]]:
    if not DATA_PATH.exists():
        return []
    with DATA_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


@tool("question_bank_query", return_direct=False)
def question_bank_query(role: str, topic: str = "", level: str = "mid", limit: int = 3) -> List[Dict[str, Any]]:
    """从本地题库中筛选适合的高频面试题。

    - role: 岗位方向，如 backend
    - topic: 知识点主题，如 redis / concurrency
    - level: 难度：junior/mid/senior
    """
    items = _load_questions()
    result: List[Dict[str, Any]] = []
    for q in items:
        if q.get("role") != role:
            continue
        if topic and topic not in q.get("tags", []):
            continue
        if level and q.get("level") != level:
            continue
        result.append(q)
        if len(result) >= limit:
            break
    return result

