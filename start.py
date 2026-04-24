import argparse
from pathlib import Path

from utils.config_loader import load_settings
from utils.logging_utils import init_logging_and_tracing
from utils.db_utils import init_db
from utils.embedding_utils import init_vector_store
from agent.chains import build_interview_chain, run_interview_session


def main() -> None:
    # Windows 终端可能默认不是 UTF-8，显式设置避免中文乱码
    try:
        import sys

        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except Exception:
        pass

    parser = argparse.ArgumentParser(description="Intelligent internship interview coach (LangChain + MCP).")
    parser.add_argument("--config", type=str, default="config/settings_example.yaml", help="Path to config yaml.")
    args = parser.parse_args()

    project_root = Path(__file__).parent
    config_path = project_root / args.config

    settings = load_settings(config_path)
    init_logging_and_tracing(settings)

    db_conn = init_db(settings, allow_fallback=True)
    if db_conn is None:
        print(
            "\n[WARN] PostgreSQL connection failed. Falling back to non-persistent long-memory mode.\n"
            "       To enable full long-term memory, start PostgreSQL and set database.dsn in config/settings_example.yaml.\n"
        )
    vector_store = init_vector_store(settings, db_conn=db_conn)

    interview_chain = build_interview_chain(settings, db_conn=db_conn, vector_store=vector_store)

    print("=== 智能实习面试教练系统 ===")
    user_id = input("请输入用户 ID（可随便填，用于模拟长时记忆）: ").strip() or "demo_user"
    role = input("请输入岗位方向（例如: backend）：").strip() or "backend"
    resume_summary = input("请输入简历摘要（可简写，你项目里的关键技术点）: ").strip()

    run_interview_session(
        chain=interview_chain,
        user_id=user_id,
        role=role,
        resume_summary=resume_summary,
    )


if __name__ == "__main__":
    main()

