from typing import Any, Dict

from langchain_core.language_models import BaseChatModel

from mcp.glm_mcp_client import GLMMCPClient
from mcp.openai_mcp_client import OpenAIMCPClient
from mcp.qwen_mcp_client import QwenMCPClient


def select_mcp_model(settings: Dict[str, Any]) -> BaseChatModel:
    """根据配置选择底层模型客户端。

    为了与 LangChain 0.2 的生态兼容，这里可以在面试中说明两层抽象：
    - MCPClient 负责统一协议
    - LangChain ChatModel 负责与 Agent 对接
    代码中可以先使用 LangChain 自带的 ChatOpenAI / 自定义 GLM 封装，
    MCPClient 更多用于“展示工程抽象思路”，避免在 Demo 中堆太多网络依赖。
    """
    from langchain_openai import ChatOpenAI
    from langchain_community.chat_models import ChatTongyi

    provider = settings.get("models", {}).get("provider", "openai")
    if provider == "glm":
        # 简化：这里仍然返回 OpenAI 兼容接口，面试时重点讲解“如何进一步封装 GLM 为 ChatModel”
        glm_cfg = settings.get("models", {}).get("glm", {})
        _ = GLMMCPClient(api_key=glm_cfg.get("api_key", ""), model=glm_cfg.get("model", "glm-4"))
        return ChatOpenAI(model="gpt-4o-mini")  # 作为占位
    if provider == "qwen":
        qwen_cfg = settings.get("models", {}).get("qwen", {})
        _ = QwenMCPClient(api_key=qwen_cfg.get("api_key", ""), model=qwen_cfg.get("model", "qwen-plus"))
        # LangChain 原生适配通义：ChatTongyi（国内环境友好）
        return ChatTongyi(
            model=qwen_cfg.get("model", "qwen-plus"),
            dashscope_api_key=qwen_cfg.get("api_key", ""),
        )
    openai_cfg = settings.get("models", {}).get("openai", {})
    _ = OpenAIMCPClient(api_key=openai_cfg.get("api_key", ""), model=openai_cfg.get("model", "gpt-4o"))
    api_base = openai_cfg.get("api_base") or None
    return ChatOpenAI(model=openai_cfg.get("model", "gpt-4o"), base_url=api_base)


def should_explain_based_on_answer(user_answer: str) -> bool:
    """非常简化的策略：基于关键词判断是否需要触发知识讲解工具。"""
    lower = (user_answer or "").lower()
    fuzzy_markers = ["不太清楚", "不是很清楚", "好像是", "大概", "记不太清", "不知道"]
    return any(m in lower for m in fuzzy_markers)

