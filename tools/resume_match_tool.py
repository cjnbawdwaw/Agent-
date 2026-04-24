from typing import Dict

from langchain.tools import tool


@tool("resume_match_analyze", return_direct=False)
def resume_match_analyze(resume_summary: str, target_role: str = "backend") -> Dict[str, str]:
    """根据简历摘要做一个非常轻量的 rule-based 匹配分析。

    实际项目可以接入专业简历解析，这里简化为关键词打分，方便在面试中重点讲“如何把外部业务系统封装成 Tool”。
    """
    text = (resume_summary or "").lower()
    score = 50
    highlights = []
    weaknesses = []

    if "redis" in text:
        score += 10
        highlights.append("具备 Redis 经验")
    else:
        weaknesses.append("缺少 Redis 实战经验")

    if "spring" in text or "django" in text or "fastapi" in text:
        score += 10
        highlights.append("有主流后端框架经验")
    else:
        weaknesses.append("后端框架实践经验可以更丰富一些")

    if "langchain" in text:
        score += 15
        highlights.append("有 LangChain 相关项目经历")

    score = min(score, 100)
    return {
        "score": str(score),
        "highlights": "；".join(highlights) or "简历亮点有待挖掘",
        "weaknesses": "；".join(weaknesses) or "整体匹配度较高",
    }

