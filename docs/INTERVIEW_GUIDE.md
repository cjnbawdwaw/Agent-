## 智能实习面试教练项目讲解指南

### 一、业务背景（1 分钟）
- **痛点**：传统模拟面试问题随机、反馈粗糙，无法针对个人薄弱点持续追踪。
- **目标**：做一个「智能实习面试教练」，能记住候选人历史表现，按薄弱知识点动态出题和讲解。

### 二、整体架构（2–3 分钟）
- **技术栈**：Python + LangChain 0.2 + ReAct Agent + MCP 抽象层 + FAISS + PostgreSQL + LangSmith；模型侧支持 OpenAI / GLM-4 / 千问 Qwen（三选一切换）。
- **文字架构图**（与代码一致）：

```mermaid
flowchart TD
  user[User_Candidate] --> cliOrApi["CLI_or_API_Entry"]
  cliOrApi --> coachAgent["InterviewCoachAgent(ReAct)"]

  subgraph models[Model_Layer(MCP)]
    gpt4o[OpenAI_GPT4o_MCP]
    glm4[GLM4_MCP]
    qwen[Qwen_MCP]
  end

  subgraph memoryLayer[Memory_Layer]
    shortMem[ShortTerm_ConversationSummary]
    longMem[LongTerm_FAISS_Postgres]
  end

  subgraph toolsLayer[Tools_Layer]
    qBank[QuestionBank_Tool]
    resumeMatch[ResumeMatch_Tool]
    explainer[KnowledgeExplainer_Tool]
  end

  coachAgent --> models
  coachAgent --> memoryLayer
  coachAgent --> toolsLayer

  longMem <--> postgres[(PostgreSQL)]
  longMem <--> faiss[FAISS_Index]
```

- **一条典型请求链路**：
  1. 用户通过 `start.py` 进入 CLI，提供岗位 + 简历摘要。
  2. 系统用简历工具做匹配分析，给出第一轮反馈。
  3. ReAct Agent 结合短时记忆、长时记忆（历史弱点），决定当前提问的知识点和工具调用。
  4. 对话中持续写入短时记忆，结束后将本次表现摘要和薄弱点写入 PostgreSQL + FAISS。

### 三、三大技术亮点（5–7 分钟）

#### 1. MCP 抽象：模型 / 工具 / 记忆统一协议
- **设计**：
  - `mcp/client_base.py` 定义统一的 `MCPClient.invoke(method, params)` 接口。
  - `openai_mcp_client.py`、`glm_mcp_client.py` 把 GPT-4o / GLM-4 SDK 封装成 MCP 客户端。
  - `memory_mcp_client.py`、`tools_mcp_client.py` 则把本地记忆模块、工具模块包装成“协议服务”。
- **优势**：
  - 对 Agent 而言，只看到标准化的 `invoke` 接口，模型或工具可以自由替换。
  - 便于未来拆分为微服务：当前是本地函数，之后可以无缝迁移到远程 MCP 服务。

#### 2. 分层记忆：短时 + 长时（FAISS + PostgreSQL）
- **短时记忆（会话内）**：
  - 使用 LangChain 的 `ConversationSummaryBufferMemory`，封装在 `memory/short_term.py`。
  - 设置 `max_token_limit`，超过阈值自动做摘要压缩，避免上下文爆炸。
- **长时记忆（跨会话）**：
  - 结构化元数据：PostgreSQL 中的 `weak_points` 表，记录 `user_id / topic / severity / hit_count / expire_at`。
  - 语义检索：FAISS 存储「错误回答摘要 + 正确答案」文本 embedding。
  - 封装在 `memory/long_term_store.py`，对外暴露 `upsert_weak_point / query_weak_points / expire_weak_points`。
- **为什么选 FAISS 而不是 Chroma**：
  - FAISS 专注向量检索，性能好、生态成熟，便于在面试中展开“召回速度 / 内存占用 / HNSW 等优化话题”。
  - 结合 PostgreSQL 可以做到「结构化过滤 + 语义检索」的分层设计，工程感更强。

#### 3. ReAct Agent 决策与工具链
- **Agent 构建**：
  - 在 `agent/chains.py` 中使用 LangChain 0.2 的 `create_tool_calling_agent + AgentExecutor`。
  - Prompt 中通过 `MessagesPlaceholder` 注入 `chat_history`，让 Agent 显式感知短时记忆。
- **工具链**：
  - 题库工具：`tools/question_bank_tool.py`，从本地 JSON 读取高频题，支持岗位/主题/难度过滤。
  - 简历匹配工具：`tools/resume_match_tool.py`，用 rule-based 方式给出初步匹配度和建议。
  - 知识点讲解工具：`tools/knowledge_explainer_tool.py`，基于 LLM 生成通俗讲解和小例题。
  - `tools/registry.py` 统一注册工具，并提供按名字调用的能力，供 MCP 层封装。
- **决策逻辑**：
  - `agent/policy.py` 中定义 `should_explain_based_on_answer`，基于“不是很清楚”等关键词自动触发讲解工具。
  - 面试时可以讲：如何进一步用模型打分（如 0–1 相关性）替换当前的 rule-based 策略。

### 四、高频问答准备（3–4 分钟）

- **Q1：为什么要做 MCP 抽象？直接用 SDK 不行吗？**
  - 直接连 SDK 在 Demo 阶段没问题，但在多模型/多工具/多团队场景下，很难统一协议。
  - MCP 带来的好处是：统一的 `invoke` 接口、标准化的请求/响应结构，Agent 只依赖协议而不依赖实现。
  - 这也为未来“下沉到网关 / 拆成独立服务”做好了架构准备。

- **Q2：短时记忆和长时记忆分别解决什么问题？**
  - 短时记忆：解决「单次对话上下文超长」的问题，用摘要压缩保留关键语义。
  - 长时记忆：解决「跨会话记不住用户历史表现」的问题，用 PostgreSQL + FAISS 持久化弱点知识点。
  - 两者分层后，既控制了 token 成本，又保证了体验连贯性。

- **Q3：长时记忆的过期/更新策略是怎么做的？**
  - 每条弱点记录携带 `expire_at`，系统定期清理已过期记录。
  - 当用户在同一知识点上多次答对时，可以降低 `severity` 或直接设置更近的过期时间。
  - 这样可以避免“记忆过重过去的错误”，鼓励正向反馈。

- **Q4：LangSmith 在这里发挥了什么作用？**
  - 通过在 `utils/logging_utils.py` 中统一初始化 LangSmith tracing，可以在 UI 上看到：
    - Agent 的思考链路（ReAct 中间步骤）。
    - 工具调用和记忆读写的完整参数与结果。
  - 便于线上调试和持续优化提示词/策略，是工业级 Agent 系统必备的可观测性组件之一。

### 五、Demo 流程建议（2–3 分钟）

1. 本地运行：
   - `pip install -r requirements.txt`
   - 根据 `config/settings_example.yaml` 配置 OpenAI / GLM、PostgreSQL。
   - 运行 `python start.py`，输入一个固定 user_id（方便二次面试复用记忆）。
2. 第一次面试：
   - 简历中刻意不写 Redis，多提 Java/后端项目。
   - 观察系统的通用高频题与匹配分析。
3. 第二次面试（同一个 user_id）：
   - 有意识地在 Redis 或多线程问题上回答“不是很清楚”，触发知识点讲解工具。
   - 结束后再开启一次会话，展示系统会优先围绕历史薄弱点继续提问。

