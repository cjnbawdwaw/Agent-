from typing import Any, Dict

from openai import OpenAI

from .client_base import MCPClient
class OpenAIMCPClient(MCPClient):
    """通过 MCP 抽象访问 OpenAI GPT-4o。

    实际上底层仍然是官方 SDK，这里重点展示：如何把模型调用包装成统一的 invoke 接口。
    """

    def __init__(self, api_key: str, model: str = "gpt-4o") -> None:
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def invoke(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        if method == "chat.completions.create":
            messages = params.get("messages", [])
            tools = params.get("tools")
            tool_choice = params.get("tool_choice")
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=tools,
                tool_choice=tool_choice,
            )
            return resp.to_dict()
        raise ValueError(f"Unsupported method for OpenAIMCPClient: {method}")

