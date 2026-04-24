from abc import ABC, abstractmethod
from typing import Any, Dict


class MCPClient(ABC):
    """极简版 MCP 客户端抽象。

    面试讲解重点：通过统一的 invoke 接口，把“模型 / 记忆 / 工具”都抽象成 MCP 服务，
    这样 Agent 层完全不关心底层是 OpenAI 还是 GLM、是本地函数还是远程微服务。
    """

    @abstractmethod
    def invoke(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError

