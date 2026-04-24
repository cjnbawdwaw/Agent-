from typing import Dict

from langchain.tools import tool
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import SystemMessage, HumanMessage


class KnowledgeExplainerTool:
    """基于大模型的知识点讲解工具封装。

    这里不直接暴露 LLM，而是包装成 LangChain Tool，方便被 ReAct Agent 以 Tool Calling 方式触发。
    """

    def __init__(self, llm: BaseChatModel) -> None:
        self.llm = llm

    @tool("knowledge_explain", return_direct=False)
    def explain(self, topic: str, user_answer: str = "") -> Dict[str, str]:
        """讲解某个后端知识点，并结合用户的错误/模糊回答给出纠正与小例题。"""
        sys = SystemMessage(
            content="你是一名后端实习面试教练，请用面试官视角、通俗语言讲解知识点，并给出一个简短的小例题。"
        )
        human = HumanMessage(
            content=f"请讲解【{topic}】这个知识点。用户之前的回答是：{user_answer or '（用户未给出回答）'}。"
        )
        resp = self.llm.invoke([sys, human])
        return {"topic": topic, "explanation": resp.content}

