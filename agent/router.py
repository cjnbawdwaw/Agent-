from typing import Any, Dict


def select_topics_for_role(role: str) -> Dict[str, Any]:
    """根据岗位选择默认高频知识点标签。

    目前只实现 backend 场景，方便在面试时聚焦一个方向讲透。
    """
    role = role.lower()
    if role == "backend":
        return {"topics": ["redis", "database", "concurrency"]}
    return {"topics": []}

