from typing import Any, Dict

from zhipuai import ZhipuAI  # type: ignore

from .client_base import MCPClient


class GLMMCPClient(MCPClient):
    """通过 MCP 抽象访问智谱清言 GLM-4。

    这样在国内环境可以完全不依赖 OpenAI，只需要在配置里切换 provider。
    """

    def __init__(self, api_key: str, model: str = "glm-4") -> None:
        self.client = ZhipuAI(api_key=api_key)
        self.model = model

    def invoke(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        if method == "chat.completions.create":
            messages = params.get("messages", [])
            tools = params.get("tools")
            # GLM 当前对 OpenAI tools 规范的兼容度有限，这里仅保留接口占位，用于讲解 MCP 思路
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=tools,
            )
            return resp.to_dict()
        raise ValueError(f"Unsupported method for GLMMCPClient: {method}")

