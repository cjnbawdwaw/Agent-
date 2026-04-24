from typing import Any, Dict, List

from langchain_core.tools import BaseTool

from .question_bank_tool import question_bank_query
from .resume_match_tool import resume_match_analyze


class ToolRegistry:
    """简单的工具注册中心。

    面试时可以用它说明：如何统一管理 Tool 集合，并在 MCP 中通过名字动态调用。
    """

    def __init__(self, extra_tools: List[BaseTool] | None = None) -> None:
        self._tools: Dict[str, BaseTool] = {
            question_bank_query.name: question_bank_query,
            resume_match_analyze.name: resume_match_analyze,
        }
        for t in extra_tools or []:
            self._tools[t.name] = t

    @property
    def tools(self) -> List[BaseTool]:
        return list(self._tools.values())

    def invoke(self, tool_name: str, **kwargs: Any) -> Any:
        if tool_name not in self._tools:
            raise ValueError(f"Unknown tool: {tool_name}")
        return self._tools[tool_name].invoke(kwargs)

