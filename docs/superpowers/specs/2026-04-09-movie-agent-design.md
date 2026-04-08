# Movie Agent - 电影推荐智能体设计文档

## 概述

基于 RAG + 知识图谱 + LangGraph 的电影推荐智能体。用户通过对话获取个性化电影推荐、人物关系查询、对比分析和类型探索。

**技术栈**: LangGraph + LangChain + Neo4j + ChromaDB + FastAPI + React + OpenRouter (GPT-4o)

**目标**: 简历项目，展示 RAG、知识图谱、Agent 编排三种技术的整合能力。

---

## 1. 数据层

### 数据源

TMDB API，拉取 popular / top_rated 列表，约 500-1000 部电影。通过 `seed_data.py` 一次性初始化。

### Neo4j 图谱结构

```
(:Movie) -[:DIRECTED_BY]-> (:Person)
(:Movie) -[:ACTED_BY]-> (:Person)
(:Movie) -[:HAS_GENRE]-> (:Genre)
(:Movie) -[:WON]-> (:Award)
(:Person) -[:ACTED_IN]-> (:Movie)   # 反向关系
```

- Movie 节点属性: `title, tmdb_id, release_date, rating, overview`
- Person 节点属性: `name, tmdb_id, known_for_department`

### ChromaDB 向量库

- 每部电影的 `overview`（剧情简介）**整条存入，不做 text splitting**（overview 通常 200-500 字符，远小于 chunk 阈值）
- TMDB reviews（影评）较长时用 `RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)` 分块后存入
- metadata 带 `tmdb_id`，方便和图谱关联
- **Embedding 模型**: `OpenAIEmbeddings(model="text-embedding-3-small")`，直接调 OpenAI API（不走 OpenRouter，OpenRouter 不支持 embedding 端点）

---

## 2. LangGraph 编排层

### State 定义

```python
from typing import Annotated
import operator

class MovieAgentState(TypedDict):
    messages: Annotated[list, operator.add]       # 对话历史（累加，必须有 reducer）
    intent: str                                    # "recommend" | "relationship" | "compare" | "explore" | "followup" | "chitchat"（每轮覆盖）
    query: str                                     # 用户原始输入（每轮覆盖）
    entities: list                                 # 从用户输入中提取的实体（每轮覆盖）
    graph_results: Annotated[list, operator.add]   # Neo4j 查询结果（累加，支持 Send() 并行）
    rag_results: Annotated[list, operator.add]     # ChromaDB 检索结果（累加，支持 Send() 并行）
    recommendations: list                          # 最终推荐/对比/路线结果（每轮覆盖）
    context_cache: dict                            # 多轮追问的上下文缓存（每轮覆盖）
```

> **注意**: `messages`、`graph_results`、`rag_results` 使用 `Annotated[list, operator.add]` reducer，
> 确保多节点/并行节点的返回值累加而非覆盖。其余字段每轮覆盖即可。

### Graph 流程

```
              ┌──────────────┐
              │   用户输入    │
              └──────┬───────┘
                     ▼
             ┌───────────────┐
             │ entity_extract │  提取电影/人物/类型实体
             └───────┬───────┘
                     ▼
             ┌───────────────┐    有 context_cache 且是追问？
             │ intent_router  │──── followup ────┐
             │ (用 Command    │                   │
             │  路由+更新state)│                   │
             └──┬──┬──┬──┬───┘                   ▼
                │  │  │  │            ┌──────────────────┐
     recommend  │  │  │  │ explore    │  followup_node    │
                │  │  │  │            │ 基于 context_cache│
                ▼  │  │  ▼            │ 做增量查询       │
        ┌────────┐ │  │ ┌──────────┐  └────────┬─────────┘
        │ graph  │ │  │ │ graph    │           │
        │ _node  │ │  │ │ _explore │           │
        └───┬────┘ │  │ └────┬─────┘           │
            ▼      │  │      ▼                 │
        ┌────────┐ │  │ ┌──────────┐           │
        │rag_node│ │  │ │rag_guide │           │
        └───┬────┘ │  │ └────┬─────┘           │
            │      │  │      │                 │
            │  relationship  │                 │
            │      │  │compare                 │
            │      ▼  ▼      │                 │
            │  ┌────────────────────┐          │
            │  │  graph_node        │          │
            │  │  (关系查询/并行×2)  │          │
            │  └────────┬───────────┘          │
            │           │                      │
            │      ┌────┴─────┐                │
            │      │rag_enrich│ (可选补充)      │
            │      └────┬─────┘                │
            │           │                      │
            ▼           ▼                      ▼
          ┌──────────────────────────────────────┐
          │          response_node                │
          │  整合结果 + 更新 context_cache         │
          │  流式输出用 get_stream_writer()        │
          └──────────────────────────────────────┘
```

### 路由方式: Command

`intent_router` 使用 `Command` 同时更新 state 和路由，替代 `add_conditional_edges`：

```python
from langgraph.types import Command
from typing import Literal

def intent_router(state: MovieAgentState) -> Command[Literal[
    "graph_node", "rag_node", "graph_explore", "followup_node", "response_node"
]]:
    intent = classify_intent(state)
    if intent == "followup" and state.get("context_cache"):
        return Command(update={"intent": "followup"}, goto="followup_node")
    elif intent == "recommend":
        return Command(update={"intent": "recommend"}, goto="graph_node")
    # ... 其他意图
```

### 错误处理与安全

```python
from langgraph.types import RetryPolicy

# 外部 API 节点加 RetryPolicy
builder.add_node("graph_node", graph_node, retry_policy=RetryPolicy(max_attempts=3))
builder.add_node("rag_node", rag_node, retry_policy=RetryPolicy(max_attempts=3))

# invoke 时设置 recursion_limit 防止无限循环
result = graph.invoke(input, config={**config, "recursion_limit": 15})
```

### 流式输出

`response_node` 使用 `get_stream_writer()` 发射自定义事件，FastAPI 端用 `graph.stream(input, config, stream_mode="custom")` 对接 SSE：

```python
from langgraph.config import get_stream_writer

def response_node(state: MovieAgentState):
    writer = get_stream_writer()
    for chunk in llm.stream(prompt):
        writer({"type": "token", "content": chunk.content})
    writer({"type": "sources", "graph": state["graph_results"], "rag": state["rag_results"]})
    return {"recommendations": final_list}
```

---

## 3. 五个核心场景

### 场景一: 个性化推荐 (recommend)

最高频场景。用户说出喜欢的片子。

1. `entity_extract` → 识别用户提到的电影
2. `graph_node` → Cypher 查这些电影的共同特征（导演风格、类型标签、主题关键词），沿关系扩展候选集
3. `rag_node` → 在候选集范围内用影评 embedding 做风格相似度匹配
4. `response_node` → 综合图谱结构相似度 + RAG 风格相似度排序输出

纯图谱只能推荐结构上相似的，RAG 补充主观风格匹配。

### 场景二: 人物关系查询 (relationship)

"这两个人合作过吗"、"这个导演的御用演员是谁"。

1. `entity_extract` → 识别人名
2. `graph_node` → 路径查询（最短路径、共同作品、出现频次）
3. `rag_enrich` → 可选，检索相关幕后故事补充
4. `response_node` → 结构化回答 + 花絮

展示知识图谱价值最直接的场景。

### 场景三: 对比分析 (compare)

用户想在两部片子之间做选择。

1. `entity_extract` → 识别两部电影
2. `graph_node` → **并行** 拉取两部电影的结构化数据（LangGraph `Send()` 实现并行）
3. `rag_enrich` → **并行** 检索两部电影的影评
4. `response_node` → LLM 多维度对比（导演、演员、评分、风格、口碑）

并行执行是 LangGraph 的亮点。

### 场景四: 类型探索 (explore)

新手想入门某个类型或某个导演的作品。

1. `entity_extract` → 识别类型或导演
2. `graph_explore` → 从类型/导演节点 BFS 扩展，按评分排序
3. `rag_guide` → 检索入门指南类内容
4. `response_node` → 生成由浅入深的观影路线

### 场景五: 多轮追问 (followup)

最能体现 LangGraph 状态管理的价值。

1. `intent_router` 检测到 `context_cache` 非空 + 用户在追问 → 路由到 `followup_node`
2. `followup_node` → 基于上轮缓存的推荐列表/查询条件做增量操作（筛选、排序、深入某一部）
3. `response_node` → 更新 `context_cache`

---

## 4. 后端架构

### 项目结构

```
movie_agent/
├── backend/
│   ├── main.py                 # FastAPI 入口
│   ├── config.py               # 环境变量、API key 管理
│   ├── api/
│   │   └── chat.py             # POST /chat SSE 接口
│   ├── graph/
│   │   ├── state.py            # MovieAgentState 定义
│   │   ├── workflow.py         # LangGraph 构建（节点注册、边定义）
│   │   └── nodes/
│   │       ├── entity_extract.py
│   │       ├── intent_router.py
│   │       ├── graph_node.py       # Neo4j 查询
│   │       ├── rag_node.py         # ChromaDB 检索
│   │       ├── followup_node.py
│   │       └── response_node.py
│   ├── services/
│   │   ├── neo4j_service.py    # Cypher 查询封装
│   │   ├── chroma_service.py   # 向量检索封装
│   │   └── tmdb_service.py     # TMDB API 封装
│   ├── scripts/
│   │   └── seed_data.py        # 数据初始化脚本
│   └── pyproject.toml
├── frontend/
│   └── ...
└── docker-compose.yml          # Neo4j + 后端一键启动
```

### API 设计

```
POST /api/chat
  Body: { "message": "推荐类似盗梦空间的电影", "thread_id": "xxx" }
  Response: SSE stream
    {
      "reply": "根据你喜欢《盗梦空间》...",
      "recommendations": [...],
      "sources": { "graph": [...], "rag": [...] }
    }

POST /api/seed
  触发数据初始化

GET /api/health
  服务健康检查
```

`thread_id` 用于 LangGraph `PostgresSaver` checkpointer，实现多轮对话状态持久化。`sources` 字段提供推荐可解释性。

> **注意**: 生产环境使用 `PostgresSaver`，不要用 `InMemorySaver`（重启丢数据）。开发阶段可用 `SqliteSaver`。

---

## 5. 前端设计

### 技术栈

React + TypeScript + Vite + Tailwind CSS

### 页面布局

单页对话式应用，左右分栏：

- **左侧 ChatPanel** — 对话消息列表，支持流式渲染
- **右侧 DetailPanel** — 电影详情 + 推荐依据（图谱路径 / 影评引用）

### 核心组件

- **ChatPanel** — 对话消息列表，支持流式渲染
- **MovieCard** — 电影推荐卡片，点击展开到详情面板
- **DetailPanel** — 电影信息 + 推荐依据（图谱匹配 / 影评风格匹配）
- **CompareView** — 对比分析时并排展示两部电影多维度对比

### 亮点

- 推荐结果标注来源（图谱匹配 / 影评风格匹配），体现可解释性
- 对比分析时用表格展示多维度差异
- 点击演员/导演名字触发关系查询

---

## 6. 部署

### Docker Compose

```yaml
services:
  neo4j:
    image: neo4j:5
    ports: [7474:7474, 7687:7687]
    volumes: [neo4j_data:/data]

  postgres:
    image: postgres:16
    ports: [5432:5432]
    environment:
      POSTGRES_DB: movie_agent
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    volumes: [postgres_data:/var/lib/postgresql/data]

  backend:
    build: ./backend
    ports: [8000:8000]
    depends_on: [neo4j, postgres]
    env_file: .env

  frontend:
    build: ./frontend
    ports: [3000:3000]
```

### 环境变量

```
# LLM (通过 OpenRouter)
OPENROUTER_API_KEY=xxx
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=openai/gpt-4o

# Embedding (直接调 OpenAI，不走 OpenRouter)
OPENAI_API_KEY=xxx

# 数据源
TMDB_API_KEY=xxx

# Neo4j
NEO4J_URI=bolt://neo4j:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=xxx

# PostgreSQL (LangGraph checkpointer)
POSTGRES_URI=postgresql://postgres:postgres@postgres:5432/movie_agent
```

---

## 7. 简历亮点总结

| 技术点 | 体现场景 |
|--------|---------|
| RAG (ChromaDB + Embedding) | 影评风格匹配、入门指南检索 |
| Knowledge Graph (Neo4j + Cypher) | 人物关系查询、结构化推荐扩展 |
| LangGraph 编排 | 意图路由、并行管道(compare)、状态管理(followup) |
| 多数据源融合 | 图谱结构分 + RAG 风格分综合排序 |
| 前后端分离 | React + FastAPI + SSE 流式 |
| 容器化部署 | docker-compose 一键启动 |
