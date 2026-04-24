from typing import Any, Dict

from .client_base import MCPClient
from tools.registry import ToolRegistry


class ToolsMCPClient(MCPClient):
    """通过统一 invoke 接口调用 LangChain Tools。

    好处：Agent 只需要知道工具名和参数，而不依赖具体 Python 函数签名。
    未来可以很自然地替换为独立工具服务。
    """

    def __init__(self, registry: ToolRegistry) -> None:
        self.registry = registry

    def invoke(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        if method != "tool.invoke":
            raise ValueError(f"Unsupported tools MCP method: {method}")
        tool_name: str = params["tool"]
        tool_args: Dict[str, Any] = params.get("args", {})
        result = self.registry.invoke(tool_name, **tool_args)
        return {"result": result}

