from typing import Any, Dict, Optional

import dashscope  # type: ignore

from .client_base import MCPClient


class QwenMCPClient(MCPClient):
    """通过 MCP 抽象访问通义千问（DashScope）。

    说明：
    - Demo 重点是“统一协议层（MCP）”而不是完整覆盖所有 DashScope 参数。
    - LangChain 侧会用 ChatTongyi 作为 ChatModel；这个类主要用于面试时展示 MCP 封装思路。
    """

    def __init__(self, api_key: str, model: str = "qwen-plus") -> None:
        dashscope.api_key = api_key
        self.model = model

    def invoke(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        if method != "chat.completions.create":
            raise ValueError(f"Unsupported method for QwenMCPClient: {method}")

        messages = params.get("messages", [])
        # DashScope 的 messages 结构与 OpenAI 略有差异，这里做最小转换
        ds_messages = [{"role": m.get("role"), "content": m.get("content")} for m in messages]

        resp = dashscope.Generation.call(
            model=self.model,
            messages=ds_messages,
            result_format="message",
        )
        return {"output": resp}

