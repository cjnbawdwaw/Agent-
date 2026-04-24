from typing import Any, Dict, Optional

from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from memory.long_term_store import LongTermMemoryStore
from memory.short_term import ShortTermMemory
from tools.knowledge_explainer_tool import KnowledgeExplainerTool
from tools.registry import ToolRegistry
from agent.policy import select_mcp_model, should_explain_based_on_answer


def build_interview_chain(settings: Dict[str, Any], db_conn: Any, vector_store: Any) -> dict:
    """
    【修复版】不再返回 AgentExecutor，而是返回一个包含所有组件的字典
    彻底解决 Pydantic 不允许动态添加属性的报错
    """
    llm: BaseChatModel = select_mcp_model(settings)
    short_mem = ShortTermMemory(llm=llm,
                                max_token_limit=settings.get("interview", {}).get("short_memory_max_tokens", 1500))
    long_mem = LongTermMemoryStore(db_conn=db_conn, vector_store=vector_store)

    knowledge_tool = KnowledgeExplainerTool(llm=llm)
    registry = ToolRegistry(extra_tools=[knowledge_tool.explain])

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "你是一名严谨但友好的后端实习面试官，会根据候选人的历史薄弱点和当前回答，提出合适的追问和讲解。",
            ),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    tools = registry.tools
    agent = create_tool_calling_agent(llm=llm, tools=tools, prompt=prompt)
    executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

    # ✅ 关键修复：不挂到 executor，而是统一返回字典
    return {
        "executor": executor,
        "short_memory": short_mem,
        "long_memory": long_mem,
        "registry": registry,
        "raw_llm": llm
    }


def run_interview_session(
        chain: dict,  # ✅ 现在这里是 dict，不是 AgentExecutor
        user_id: str,
        role: str,
        resume_summary: str,
        max_rounds: Optional[int] = None,
) -> None:
    """
    【修复版】从字典中获取所有组件，不再访问 executor 不存在的属性
    """
    # ✅ 从字典里取出所有组件
    executor = chain["executor"]
    short_memory = chain["short_memory"]
    long_memory = chain["long_memory"]
    registry = chain["registry"]

    cfg_rounds = max_rounds or 6
    from tools.resume_match_tool import resume_match_analyze

    print("\n=== 简历匹配分析 ===")
    match_res = resume_match_analyze.invoke({"resume_summary": resume_summary, "target_role": role})
    print(match_res)

    print("\n=== 面试开始（输入 exit 结束） ===")
    history_input = ""
    for round_idx in range(1, cfg_rounds + 1):
        user_input = input(f"\n第 {round_idx} 轮，你的回答/提问：")
        if user_input.strip().lower() == "exit":
            break

        # ✅ 使用短时记忆
        mem_vars = short_memory.load_memory_variables({"input": user_input})
        resp = executor.invoke({"input": user_input, **mem_vars})
        output_text = resp.get("output") if isinstance(resp, dict) else str(resp)
        print(f"\n面试官：{output_text}")

        # ✅ 保存到短时记忆
        short_memory.save_context({"input": user_input}, {"output": output_text})
        history_input += f"\nQ: {user_input}\nA: {output_text}"

        # 讲解 + 长时记忆
        if should_explain_based_on_answer(user_input):
            topic_hint = "Redis 缓存穿透" if "redis" in user_input.lower() else "Java 多线程基础"
            explain_res = registry.invoke("knowledge_explain", topic=topic_hint, user_answer=user_input)
            print(f"\n【知识点讲解】{explain_res['explanation']}")
            long_memory.upsert_weak_point(
                user_id=user_id,
                topic=topic_hint,
                related_tags=[role],
                severity=2,
                explanation=user_input,
                correct_answer=explain_res["explanation"],
            )