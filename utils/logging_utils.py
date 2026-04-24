import os
from typing import Any, Dict

from langsmith import Client as LangSmithClient  # type: ignore


def init_logging_and_tracing(settings: Dict[str, Any]) -> None:
    """初始化基础日志和 LangSmith 追踪。

    为了简化，本项目直接依赖 LangSmith 的全局配置，面试时可以重点讲：如何通过
    tracing 观察 Agent 决策与工具/记忆调用链路。
    """
    langsmith_cfg = settings.get("langsmith", {})
    enabled = bool(langsmith_cfg.get("enabled", False))
    if not enabled:
        return

    os.environ.setdefault("LANGSMITH_API_KEY", langsmith_cfg.get("api_key", ""))
    os.environ.setdefault("LANGCHAIN_TRACING_V2", "true")
    os.environ.setdefault("LANGCHAIN_PROJECT", langsmith_cfg.get("project", "langchain-mcp-interview-coach"))

    # 触发一次 Client 初始化，若配置不正确会在控制台给出清晰报错，便于排查。
    _ = LangSmithClient()

