from pathlib import Path

import streamlit as st

from utils.config_loader import load_settings
from utils.logging_utils import init_logging_and_tracing
from utils.db_utils import init_db
from utils.embedding_utils import init_vector_store
from agent.chains import build_interview_chain
from agent.policy import should_explain_based_on_answer


@st.cache_resource
def init_backend():
    """初始化后端组件（配置、数据库、向量库、Agent 链）。"""
    project_root = Path(__file__).parent
    config_path = project_root / "config" / "settings_example.yaml"

    settings = load_settings(config_path)
    init_logging_and_tracing(settings)

    db_conn = init_db(settings, allow_fallback=True)
    vector_store = init_vector_store(settings, db_conn=db_conn)
    chain = build_interview_chain(settings, db_conn=db_conn, vector_store=vector_store)

    return settings, chain


def main() -> None:
    st.set_page_config(page_title="智能实习面试教练", page_icon="🎯", layout="centered")
    st.title("🎯 智能实习面试教练（LangChain + MCP）")

    settings, chain = init_backend()

    with st.sidebar:
        st.header("候选人信息")
        user_id = st.text_input("用户 ID（用于区分长时记忆）", value="demo_user")
        role = st.selectbox("面试岗位方向", ["backend"], index=0)
        resume_summary = st.text_area(
            "简历摘要（可简写技术关键词）",
            height=120,
            placeholder="如：Java 后端，Spring Boot，MySQL，Redis，有一个 LangChain 项目…",
        )

        if st.button("开始新一轮面试", type="primary"):
            st.session_state["chat_history"] = []
            st.session_state["user_id"] = user_id
            st.session_state["role"] = role
            st.session_state["resume_summary"] = resume_summary
            st.session_state["initialized"] = True
            st.rerun()

    if "initialized" not in st.session_state:
        st.info("请先在左侧填写候选人信息，并点击“开始新一轮面试”。")
        return

    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

    st.subheader("面试对话")

    for speaker, text in st.session_state["chat_history"]:
        st.chat_message("user" if speaker == "user" else "assistant").markdown(text)

    user_input = st.chat_input("请输入你的回答或向面试官提问…")
    if not user_input:
        return

    st.chat_message("user").markdown(user_input)
    st.session_state["chat_history"].append(("user", user_input))

    executor = chain["executor"]
    short_memory = chain["short_memory"]
    long_memory = chain["long_memory"]
    registry = chain["registry"]

    mem_vars = short_memory.load_memory_variables({"input": user_input})
    resp = executor.invoke({"input": user_input, **mem_vars})
    output_text = resp.get("output") if isinstance(resp, dict) else str(resp)

    st.chat_message("assistant").markdown(output_text)
    st.session_state["chat_history"].append(("assistant", output_text))

    short_memory.save_context({"input": user_input}, {"output": output_text})

    if should_explain_based_on_answer(user_input):
        topic_hint = "Redis 缓存穿透" if "redis" in user_input.lower() else "Java 多线程基础"
        explain_res = registry.invoke("knowledge_explain", topic=topic_hint, user_answer=user_input)
        explain_text = explain_res["explanation"]

        st.chat_message("assistant").markdown(f"**【知识点讲解 - {topic_hint}】**\n\n{explain_text}")
        st.session_state["chat_history"].append(("assistant", f"【知识点讲解】{explain_text}"))

        long_memory.upsert_weak_point(
            user_id=st.session_state["user_id"],
            topic=topic_hint,
            related_tags=[st.session_state["role"]],
            severity=2,
            explanation=user_input,
            correct_answer=explain_text,
        )


if __name__ == "__main__":
    main()
