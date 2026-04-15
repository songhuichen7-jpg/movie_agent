# Movie Agent

一个基于 LangGraph 的电影问答与推荐助手，结合知识图谱、向量检索和流式对话体验，帮助用户完成电影推荐、关系查询、类型探索和多轮追问。

## 项目能力

- 流式聊天：后端通过 SSE 持续返回推理步骤与回答内容
- 图谱查询：基于 Neo4j 查询电影、演员、导演和类型关系
- 向量检索：基于 Chroma 检索影评与剧情相关内容
- 多轮对话：使用 LangGraph 组织节点流程并保留对话线程
- 双栏界面：左侧聊天，右侧展示推荐电影详情和来源信息

## 技术栈

- Backend: FastAPI, LangChain, LangGraph
- Frontend: React 19, TypeScript, Vite, Tailwind CSS
- Data: Neo4j, PostgreSQL, ChromaDB
- LLM / Embedding: OpenRouter, OpenAI embedding model

## 目录结构

```text
movie_agent/
├── backend/        # FastAPI 接口、LangGraph 工作流、数据服务
├── frontend/       # React 前端界面
├── tests/          # 后端测试
├── chroma_db/      # 本地 Chroma 持久化数据
├── docker-compose.yml
└── pyproject.toml
```

## 环境要求

- Python 3.13+
- Node.js 20+
- `uv`
- Docker / Docker Compose

## 环境变量

在项目根目录创建 `.env`，至少补齐下面这些配置：

```env
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=openai/gpt-4o
EMBEDDING_MODEL=openai/text-embedding-3-small

TMDB_API_KEY=your_tmdb_api_key

NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=neo4jpassword

POSTGRES_URI=postgresql://postgres:postgres@localhost:5432/movie_agent
CHROMA_PERSIST_DIR=./chroma_db
ALLOWED_ORIGINS=*
```

## 本地启动

1. 启动基础依赖：

```bash
docker compose up -d
```

2. 安装后端依赖并启动服务：

```bash
uv sync
uv run uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

3. 安装并启动前端：

```bash
cd frontend
npm install
npm run dev
```

默认访问地址：

- 前端: `http://localhost:5173`
- 后端: `http://localhost:8000`
- 健康检查: `http://localhost:8000/api/health`

## 数据初始化

项目提供了一个从 TMDB 拉取电影数据并写入 Neo4j / ChromaDB 的脚本：

```bash
uv run python -m backend.scripts.seed_data
```

也可以指定页数和跳过数量：

```bash
uv run python -m backend.scripts.seed_data 5 0
```

## API

- `POST /api/chat`：流式聊天接口
- `GET /api/movie/{tmdb_id}`：获取电影详情
- `GET /api/health`：服务健康检查

## 测试

运行后端测试：

```bash
uv run pytest
```
