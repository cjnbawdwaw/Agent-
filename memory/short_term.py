from typing import Any, Dict

from langchain.memory import ConversationSummaryBufferMemory
from langchain_core.language_models import BaseChatModel


class ShortTermMemory:
    """对 ConversationSummaryBufferMemory 的轻量封装。

    亮点：展示如何用“摘要压缩”解决长对话导致的上下文超限问题。
    """

    def __init__(self, llm: BaseChatModel, max_token_limit: int = 1500) -> None:
        self.memory = ConversationSummaryBufferMemory(
            llm=llm,
            max_token_limit=max_token_limit,
            return_messages=True,
            memory_key="chat_history",
            input_key="input",
            output_key="output",
        )

    def load_memory_variables(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        return self.memory.load_memory_variables(inputs)

    def save_context(self, inputs: Dict[str, Any], outputs: Dict[str, Any]) -> None:
        self.memory.save_context(inputs, outputs)

