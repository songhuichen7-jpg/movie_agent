# Movie Agent 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建基于 RAG + 知识图谱 + LangGraph 的电影推荐智能体，支持个性化推荐、人物关系查询、对比分析、类型探索和多轮追问五大场景。

**Architecture:** FastAPI 后端通过 LangGraph 编排 Agent 工作流，使用 Neo4j 存储电影知识图谱，ChromaDB 存储影评/剧情向量，LLM 通过 OpenRouter 调用 GPT-4o。React 前端通过 SSE 接收流式响应。

**Tech Stack:** Python 3.13, FastAPI, LangGraph, LangChain, Neo4j 5, ChromaDB, OpenAI Embeddings, React + TypeScript + Vite + Tailwind CSS, Docker Compose, uv

**设计文档:** `docs/superpowers/specs/2026-04-09-movie-agent-design.md`

---

## 文件结构

```
movie_agent/
├── backend/
│   ├── pyproject.toml              # 依赖声明
│   ├── main.py                     # FastAPI 入口 + CORS + 路由挂载
│   ├── config.py                   # pydantic-settings 环境变量管理
│   ├── api/
│   │   └── chat.py                 # POST /api/chat SSE 接口 + GET /api/health
│   ├── graph/
│   │   ├── state.py                # MovieAgentState TypedDict 定义
│   │   ├── workflow.py             # StateGraph 构建、节点注册、边定义、compile
│   │   └── nodes/
│   │       ├── entity_extract.py   # LLM 实体提取节点
│   │       ├── intent_router.py    # LLM 意图分类 + Command 路由
│   │       ├── graph_node.py       # Neo4j Cypher 查询节点
│   │       ├── rag_node.py         # ChromaDB 向量检索节点
│   │       ├── followup_node.py    # 多轮追问增量查询节点
│   │       └── response_node.py    # LLM 结果整合 + 流式输出节点
│   ├── services/
│   │   ├── neo4j_service.py        # Neo4j driver 封装 + Cypher 查询方法
│   │   ├── chroma_service.py       # ChromaDB 客户端封装 + 检索方法
│   │   ├── tmdb_service.py         # TMDB API httpx 封装
│   │   └── llm_service.py          # ChatOpenAI(OpenRouter) + OpenAIEmbeddings 初始化
│   └── scripts/
│       └── seed_data.py            # 数据初始化：TMDB → Neo4j + ChromaDB
├── frontend/
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── index.html
│   └── src/
│       ├── main.tsx                # React 入口
│       ├── App.tsx                 # 主布局：左右分栏
│       ├── api/
│       │   └── chat.ts            # SSE fetch 封装
│       ├── components/
│       │   ├── ChatPanel.tsx       # 对话消息列表
│       │   ├── MessageBubble.tsx   # 单条消息气泡
│       │   ├── MovieCard.tsx       # 电影推荐卡片
│       │   ├── DetailPanel.tsx     # 右侧电影详情面板
│       │   └── CompareView.tsx     # 对比分析双栏视图
│       ├── hooks/
│       │   └── useChat.ts         # SSE 对话状态管理 hook
│       └── types/
│           └── index.ts           # TypeScript 类型定义
├── docker-compose.yml              # Neo4j + PostgreSQL + backend + frontend
├── .env.example                    # 环境变量模板
└── tests/
    ├── conftest.py                 # pytest fixtures
    ├── test_config.py
    ├── test_tmdb_service.py
    ├── test_neo4j_service.py
    ├── test_chroma_service.py
    ├── test_state.py
    ├── test_entity_extract.py
    ├── test_intent_router.py
    ├── test_graph_node.py
    ├── test_rag_node.py
    ├── test_followup_node.py
    ├── test_response_node.py
    ├── test_workflow.py
    └── test_chat_api.py
```

---

## Task 1: 项目初始化与依赖配置

> **参考技能:** `langchain-dependencies`

**Files:**
- Create: `backend/pyproject.toml`
- Create: `docker-compose.yml`
- Create: `.env.example`
- Create: `.gitignore`

- [ ] **Step 1: 初始化 git 仓库**

```bash
cd /Users/veko/code/agent_learn/movie_agent
git init
```

- [ ] **Step 2: 创建 `.gitignore`**

```gitignore
__pycache__/
*.pyc
.venv/
.env
node_modules/
dist/
.chroma/
*.db
```

- [ ] **Step 3: 创建 `docker-compose.yml`**

```yaml
services:
  neo4j:
    image: neo4j:5
    ports:
      - "7474:7474"
      - "7687:7687"
    environment:
      NEO4J_AUTH: neo4j/neo4jpassword
    volumes:
      - neo4j_data:/data

  postgres:
    image: postgres:16
    ports:
      - "5432:5432"
    environment:
      POSTGRES_DB: movie_agent
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  neo4j_data:
  postgres_data:
```

- [ ] **Step 4: 创建 `.env.example`**

```env
# LLM (通过 OpenRouter)
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=openai/gpt-4o

# Embedding (直接调 OpenAI)
OPENAI_API_KEY=your_openai_api_key

# 数据源
TMDB_API_KEY=your_tmdb_api_key

# Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=neo4jpassword

# PostgreSQL (LangGraph checkpointer)
POSTGRES_URI=postgresql://postgres:postgres@localhost:5432/movie_agent
```

- [ ] **Step 5: 初始化 backend 项目**

```bash
cd /Users/veko/code/agent_learn/movie_agent
mkdir -p backend
```

- [ ] **Step 6: 创建 `backend/pyproject.toml`**

```toml
[project]
name = "movie-agent"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn>=0.30.0",
    "langchain>=0.3.0",
    "langchain-openai>=0.2.0",
    "langchain-chroma>=0.2.0",
    "langchain-community>=0.3.0",
    "langgraph>=0.2.0",
    "langgraph-checkpoint-postgres>=2.0.0",
    "neo4j>=5.0.0",
    "httpx>=0.27.0",
    "pydantic-settings>=2.0.0",
    "python-dotenv>=1.0.0",
    "sse-starlette>=2.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.24.0",
    "pytest-httpx>=0.30.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

- [ ] **Step 7: 安装依赖**

```bash
cd /Users/veko/code/agent_learn/movie_agent/backend
uv venv
uv pip install -e ".[dev]"
```

- [ ] **Step 8: 启动基础设施**

```bash
cd /Users/veko/code/agent_learn/movie_agent
docker-compose up -d neo4j postgres
```

验证：
- Neo4j: 浏览器打开 `http://localhost:7474`，能看到登录页面
- PostgreSQL: `docker-compose exec postgres psql -U postgres -d movie_agent -c "SELECT 1;"`

- [ ] **Step 9: 提交**

```bash
git add .gitignore docker-compose.yml .env.example backend/pyproject.toml
git commit -m "chore: 初始化项目结构与依赖配置"
```

---

## Task 2: 配置管理与 LLM 服务

> **参考技能:** `langchain-fundamentals`

**Files:**
- Create: `backend/config.py`
- Create: `backend/services/llm_service.py`
- Create: `tests/test_config.py`

- [ ] **Step 1: 编写 config 测试**

```python
# tests/test_config.py
import os
import pytest


def test_config_loads_from_env(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
    monkeypatch.setenv("OPENROUTER_MODEL", "openai/gpt-4o")
    monkeypatch.setenv("OPENAI_API_KEY", "test-openai-key")
    monkeypatch.setenv("TMDB_API_KEY", "test-tmdb-key")
    monkeypatch.setenv("NEO4J_URI", "bolt://localhost:7687")
    monkeypatch.setenv("NEO4J_USER", "neo4j")
    monkeypatch.setenv("NEO4J_PASSWORD", "test")
    monkeypatch.setenv("POSTGRES_URI", "postgresql://postgres:postgres@localhost:5432/movie_agent")

    from backend.config import Settings
    settings = Settings()

    assert settings.openrouter_api_key == "test-key"
    assert settings.openai_api_key == "test-openai-key"
    assert settings.tmdb_api_key == "test-tmdb-key"
    assert settings.neo4j_uri == "bolt://localhost:7687"
    assert settings.postgres_uri == "postgresql://postgres:postgres@localhost:5432/movie_agent"
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
cd /Users/veko/code/agent_learn/movie_agent
uv run pytest tests/test_config.py -v
```

预期：FAIL，`ModuleNotFoundError: No module named 'backend'`

- [ ] **Step 3: 实现 `backend/config.py`**

```python
# backend/config.py
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # LLM (OpenRouter)
    openrouter_api_key: str
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = "openai/gpt-4o"

    # Embedding (OpenAI 直连)
    openai_api_key: str

    # TMDB
    tmdb_api_key: str

    # Neo4j
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "neo4jpassword"

    # PostgreSQL
    postgres_uri: str = "postgresql://postgres:postgres@localhost:5432/movie_agent"

    model_config = {"env_file": ".env", "extra": "ignore"}
```

- [ ] **Step 4: 创建 `backend/__init__.py` 和目录结构**

```bash
touch backend/__init__.py
mkdir -p backend/services backend/api backend/graph/nodes backend/scripts
touch backend/services/__init__.py backend/api/__init__.py backend/graph/__init__.py backend/graph/nodes/__init__.py
```

- [ ] **Step 5: 运行测试，确认通过**

```bash
cd /Users/veko/code/agent_learn/movie_agent
uv run pytest tests/test_config.py -v
```

预期：PASS

- [ ] **Step 6: 实现 `backend/services/llm_service.py`**

```python
# backend/services/llm_service.py
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from backend.config import Settings


def create_llm(settings: Settings) -> ChatOpenAI:
    """创建 LLM 实例，通过 OpenRouter 调用 GPT-4o。"""
    return ChatOpenAI(
        model=settings.openrouter_model,
        api_key=settings.openrouter_api_key,
        base_url=settings.openrouter_base_url,
        temperature=0,
    )


def create_embeddings(settings: Settings) -> OpenAIEmbeddings:
    """创建 Embedding 实例，直接调 OpenAI API。"""
    return OpenAIEmbeddings(
        model="text-embedding-3-small",
        api_key=settings.openai_api_key,
    )
```

- [ ] **Step 7: 提交**

```bash
git add backend/ tests/test_config.py
git commit -m "feat: 添加配置管理与 LLM 服务初始化"
```

---

## Task 3: TMDB 数据服务

> **参考技能:** 无特定技能，标准 httpx 封装

**Files:**
- Create: `backend/services/tmdb_service.py`
- Create: `tests/test_tmdb_service.py`

- [ ] **Step 1: 编写 TMDB 服务测试**

```python
# tests/test_tmdb_service.py
import pytest
import httpx

from backend.services.tmdb_service import TMDBService


@pytest.fixture
def tmdb_service():
    return TMDBService(api_key="fake-key", base_url="https://api.themoviedb.org/3")


def test_parse_movie_detail(tmdb_service):
    raw = {
        "id": 550,
        "title": "Fight Club",
        "overview": "An insomniac office worker...",
        "release_date": "1999-10-15",
        "vote_average": 8.4,
        "genres": [{"id": 18, "name": "Drama"}],
    }
    movie = tmdb_service.parse_movie(raw)
    assert movie["tmdb_id"] == 550
    assert movie["title"] == "Fight Club"
    assert movie["rating"] == 8.4
    assert movie["genres"] == ["Drama"]


def test_parse_credits(tmdb_service):
    raw_credits = {
        "cast": [
            {"id": 819, "name": "Edward Norton", "known_for_department": "Acting", "order": 0},
            {"id": 287, "name": "Brad Pitt", "known_for_department": "Acting", "order": 1},
        ],
        "crew": [
            {"id": 7467, "name": "David Fincher", "job": "Director", "known_for_department": "Directing"},
            {"id": 999, "name": "Someone", "job": "Producer", "known_for_department": "Production"},
        ],
    }
    result = tmdb_service.parse_credits(raw_credits)
    assert len(result["actors"]) == 2
    assert result["actors"][0]["name"] == "Edward Norton"
    assert len(result["directors"]) == 1
    assert result["directors"][0]["name"] == "David Fincher"
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_tmdb_service.py -v
```

预期：FAIL

- [ ] **Step 3: 实现 `backend/services/tmdb_service.py`**

```python
# backend/services/tmdb_service.py
import httpx


class TMDBService:
    def __init__(self, api_key: str, base_url: str = "https://api.themoviedb.org/3"):
        self.api_key = api_key
        self.base_url = base_url
        self.client = httpx.AsyncClient(
            base_url=base_url,
            params={"api_key": api_key, "language": "zh-CN"},
            timeout=30.0,
        )

    def parse_movie(self, raw: dict) -> dict:
        return {
            "tmdb_id": raw["id"],
            "title": raw["title"],
            "overview": raw.get("overview", ""),
            "release_date": raw.get("release_date", ""),
            "rating": raw.get("vote_average", 0.0),
            "genres": [g["name"] for g in raw.get("genres", [])],
        }

    def parse_credits(self, raw_credits: dict) -> dict:
        actors = [
            {
                "tmdb_id": p["id"],
                "name": p["name"],
                "known_for_department": p.get("known_for_department", "Acting"),
            }
            for p in raw_credits.get("cast", [])[:10]  # 取前 10 个演员
        ]
        directors = [
            {
                "tmdb_id": p["id"],
                "name": p["name"],
                "known_for_department": p.get("known_for_department", "Directing"),
            }
            for p in raw_credits.get("crew", [])
            if p.get("job") == "Director"
        ]
        return {"actors": actors, "directors": directors}

    async def fetch_popular_movies(self, pages: int = 5) -> list[dict]:
        movies = []
        for page in range(1, pages + 1):
            resp = await self.client.get(f"/movie/popular", params={"page": page})
            resp.raise_for_status()
            movies.extend(resp.json()["results"])
        return movies

    async def fetch_movie_detail(self, tmdb_id: int) -> dict:
        resp = await self.client.get(f"/movie/{tmdb_id}")
        resp.raise_for_status()
        return resp.json()

    async def fetch_movie_credits(self, tmdb_id: int) -> dict:
        resp = await self.client.get(f"/movie/{tmdb_id}/credits")
        resp.raise_for_status()
        return resp.json()

    async def fetch_movie_reviews(self, tmdb_id: int) -> list[str]:
        resp = await self.client.get(
            f"/movie/{tmdb_id}/reviews",
            params={"language": "en-US"},  # 影评用英文，数据更丰富
        )
        resp.raise_for_status()
        return [r["content"] for r in resp.json().get("results", [])]

    async def close(self):
        await self.client.aclose()
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_tmdb_service.py -v
```

预期：PASS

- [ ] **Step 5: 提交**

```bash
git add backend/services/tmdb_service.py tests/test_tmdb_service.py
git commit -m "feat: 添加 TMDB API 数据服务"
```

---

## Task 4: Neo4j 图谱服务

> **参考技能:** 无特定技能，标准 Neo4j Python driver

**Files:**
- Create: `backend/services/neo4j_service.py`
- Create: `tests/test_neo4j_service.py`

- [ ] **Step 1: 编写 Neo4j 服务测试**

```python
# tests/test_neo4j_service.py
import pytest

from backend.services.neo4j_service import Neo4jService


def test_build_create_movie_cypher():
    movie = {
        "tmdb_id": 550,
        "title": "Fight Club",
        "overview": "An insomniac...",
        "release_date": "1999-10-15",
        "rating": 8.4,
    }
    cypher, params = Neo4jService.build_merge_movie_cypher(movie)
    assert "MERGE" in cypher
    assert params["tmdb_id"] == 550
    assert params["title"] == "Fight Club"


def test_build_relationship_cypher():
    cypher, params = Neo4jService.build_directed_by_cypher(
        movie_tmdb_id=550, person_tmdb_id=7467
    )
    assert "DIRECTED_BY" in cypher
    assert params["movie_id"] == 550
    assert params["person_id"] == 7467


def test_build_find_similar_by_director_cypher():
    cypher, params = Neo4jService.build_find_similar_cypher(
        tmdb_ids=[550, 680], strategy="director"
    )
    assert "DIRECTED_BY" in cypher
    assert params["input_ids"] == [550, 680]
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_neo4j_service.py -v
```

预期：FAIL

- [ ] **Step 3: 实现 `backend/services/neo4j_service.py`**

```python
# backend/services/neo4j_service.py
from neo4j import AsyncGraphDatabase, AsyncDriver


class Neo4jService:
    def __init__(self, uri: str, user: str, password: str):
        self.driver: AsyncDriver = AsyncGraphDatabase.driver(uri, auth=(user, password))

    async def close(self):
        await self.driver.close()

    async def run_query(self, cypher: str, params: dict | None = None) -> list[dict]:
        async with self.driver.session() as session:
            result = await session.run(cypher, params or {})
            return [record.data() async for record in result]

    # --- Cypher 构建方法（纯函数，方便测试） ---

    @staticmethod
    def build_merge_movie_cypher(movie: dict) -> tuple[str, dict]:
        cypher = """
        MERGE (m:Movie {tmdb_id: $tmdb_id})
        SET m.title = $title, m.overview = $overview,
            m.release_date = $release_date, m.rating = $rating
        """
        params = {
            "tmdb_id": movie["tmdb_id"],
            "title": movie["title"],
            "overview": movie.get("overview", ""),
            "release_date": movie.get("release_date", ""),
            "rating": movie.get("rating", 0.0),
        }
        return cypher, params

    @staticmethod
    def build_merge_person_cypher(person: dict) -> tuple[str, dict]:
        cypher = """
        MERGE (p:Person {tmdb_id: $tmdb_id})
        SET p.name = $name, p.known_for_department = $department
        """
        return cypher, {
            "tmdb_id": person["tmdb_id"],
            "name": person["name"],
            "department": person.get("known_for_department", ""),
        }

    @staticmethod
    def build_directed_by_cypher(movie_tmdb_id: int, person_tmdb_id: int) -> tuple[str, dict]:
        cypher = """
        MATCH (m:Movie {tmdb_id: $movie_id}), (p:Person {tmdb_id: $person_id})
        MERGE (m)-[:DIRECTED_BY]->(p)
        """
        return cypher, {"movie_id": movie_tmdb_id, "person_id": person_tmdb_id}

    @staticmethod
    def build_acted_by_cypher(movie_tmdb_id: int, person_tmdb_id: int) -> tuple[str, dict]:
        cypher = """
        MATCH (m:Movie {tmdb_id: $movie_id}), (p:Person {tmdb_id: $person_id})
        MERGE (m)-[:ACTED_BY]->(p)
        MERGE (p)-[:ACTED_IN]->(m)
        """
        return cypher, {"movie_id": movie_tmdb_id, "person_id": person_tmdb_id}

    @staticmethod
    def build_has_genre_cypher(movie_tmdb_id: int, genre_name: str) -> tuple[str, dict]:
        cypher = """
        MATCH (m:Movie {tmdb_id: $movie_id})
        MERGE (g:Genre {name: $genre_name})
        MERGE (m)-[:HAS_GENRE]->(g)
        """
        return cypher, {"movie_id": movie_tmdb_id, "genre_name": genre_name}

    @staticmethod
    def build_find_similar_cypher(tmdb_ids: list[int], strategy: str = "director") -> tuple[str, dict]:
        if strategy == "director":
            cypher = """
            MATCH (m:Movie)-[:DIRECTED_BY]->(d:Person)<-[:DIRECTED_BY]-(other:Movie)
            WHERE m.tmdb_id IN $input_ids AND NOT other.tmdb_id IN $input_ids
            RETURN DISTINCT other.tmdb_id AS tmdb_id, other.title AS title,
                   other.rating AS rating, d.name AS shared_director
            ORDER BY other.rating DESC
            LIMIT 20
            """
        elif strategy == "genre":
            cypher = """
            MATCH (m:Movie)-[:HAS_GENRE]->(g:Genre)<-[:HAS_GENRE]-(other:Movie)
            WHERE m.tmdb_id IN $input_ids AND NOT other.tmdb_id IN $input_ids
            WITH other, COUNT(DISTINCT g) AS shared_genres
            RETURN other.tmdb_id AS tmdb_id, other.title AS title,
                   other.rating AS rating, shared_genres
            ORDER BY shared_genres DESC, other.rating DESC
            LIMIT 20
            """
        else:
            cypher = """
            MATCH (m:Movie)-[:DIRECTED_BY]->(d:Person)<-[:DIRECTED_BY]-(other:Movie)
            WHERE m.tmdb_id IN $input_ids AND NOT other.tmdb_id IN $input_ids
            RETURN DISTINCT other.tmdb_id AS tmdb_id, other.title AS title, other.rating AS rating
            ORDER BY other.rating DESC
            LIMIT 20
            """
        return cypher, {"input_ids": tmdb_ids}

    @staticmethod
    def build_relationship_query_cypher(person_name_a: str, person_name_b: str) -> tuple[str, dict]:
        cypher = """
        MATCH (a:Person {name: $name_a})-[:DIRECTED_BY|ACTED_BY*1..2]-(m:Movie)-[:DIRECTED_BY|ACTED_BY*1..2]-(b:Person {name: $name_b})
        RETURN DISTINCT m.title AS movie, m.tmdb_id AS tmdb_id
        LIMIT 20
        """
        return cypher, {"name_a": person_name_a, "name_b": person_name_b}

    @staticmethod
    def build_explore_genre_cypher(genre_name: str) -> tuple[str, dict]:
        cypher = """
        MATCH (g:Genre {name: $genre_name})<-[:HAS_GENRE]-(m:Movie)
        RETURN m.tmdb_id AS tmdb_id, m.title AS title, m.rating AS rating
        ORDER BY m.rating DESC
        LIMIT 20
        """
        return cypher, {"genre_name": genre_name}
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_neo4j_service.py -v
```

预期：PASS

- [ ] **Step 5: 提交**

```bash
git add backend/services/neo4j_service.py tests/test_neo4j_service.py
git commit -m "feat: 添加 Neo4j 图谱服务与 Cypher 查询构建"
```

---

## Task 5: ChromaDB 向量检索服务

> **参考技能:** `langchain-rag`

**Files:**
- Create: `backend/services/chroma_service.py`
- Create: `tests/test_chroma_service.py`

- [ ] **Step 1: 编写 ChromaDB 服务测试**

```python
# tests/test_chroma_service.py
import pytest

from backend.services.chroma_service import ChromaService
from langchain_core.documents import Document


@pytest.fixture
def chroma_service(tmp_path):
    """使用临时目录创建 ChromaDB 服务，测试完自动清理。"""
    from langchain_openai import OpenAIEmbeddings
    from unittest.mock import MagicMock

    # mock embeddings 避免真实 API 调用
    mock_embeddings = MagicMock(spec=OpenAIEmbeddings)
    mock_embeddings.embed_documents.return_value = [[0.1] * 1536, [0.2] * 1536]
    mock_embeddings.embed_query.return_value = [0.1] * 1536

    service = ChromaService(
        persist_directory=str(tmp_path / "chroma"),
        embeddings=mock_embeddings,
    )
    return service


def test_add_movie_overviews(chroma_service):
    movies = [
        {"tmdb_id": 550, "title": "Fight Club", "overview": "An insomniac office worker..."},
        {"tmdb_id": 680, "title": "Pulp Fiction", "overview": "The lives of two mob hitmen..."},
    ]
    chroma_service.add_movie_overviews(movies)
    assert chroma_service.overview_collection.count() == 2


def test_search_returns_results(chroma_service):
    movies = [
        {"tmdb_id": 550, "title": "Fight Club", "overview": "An insomniac office worker..."},
        {"tmdb_id": 680, "title": "Pulp Fiction", "overview": "The lives of two mob hitmen..."},
    ]
    chroma_service.add_movie_overviews(movies)
    results = chroma_service.search_similar("dark psychological thriller", k=2)
    assert len(results) <= 2
    assert all("tmdb_id" in r.metadata for r in results)
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_chroma_service.py -v
```

预期：FAIL

- [ ] **Step 3: 实现 `backend/services/chroma_service.py`**

```python
# backend/services/chroma_service.py
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


class ChromaService:
    def __init__(self, persist_directory: str, embeddings: OpenAIEmbeddings):
        self.embeddings = embeddings
        self.persist_directory = persist_directory
        self.overview_store = Chroma(
            collection_name="movie_overviews",
            persist_directory=persist_directory,
            embedding_function=embeddings,
        )
        self.review_store = Chroma(
            collection_name="movie_reviews",
            persist_directory=persist_directory,
            embedding_function=embeddings,
        )
        self.review_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=200
        )

    @property
    def overview_collection(self):
        return self.overview_store._collection

    def add_movie_overviews(self, movies: list[dict]) -> None:
        docs = [
            Document(
                page_content=m["overview"],
                metadata={"tmdb_id": m["tmdb_id"], "title": m["title"]},
            )
            for m in movies
            if m.get("overview")
        ]
        if docs:
            self.overview_store.add_documents(docs)

    def add_movie_reviews(self, tmdb_id: int, title: str, reviews: list[str]) -> None:
        docs = [
            Document(
                page_content=r,
                metadata={"tmdb_id": tmdb_id, "title": title},
            )
            for r in reviews
        ]
        splits = self.review_splitter.split_documents(docs)
        if splits:
            self.review_store.add_documents(splits)

    def search_similar(
        self, query: str, k: int = 5, filter_tmdb_ids: list[int] | None = None
    ) -> list[Document]:
        search_kwargs: dict = {"k": k}
        if filter_tmdb_ids:
            search_kwargs["filter"] = {"tmdb_id": {"$in": filter_tmdb_ids}}
        return self.overview_store.similarity_search(query, **search_kwargs)

    def search_reviews(
        self, query: str, k: int = 5, filter_tmdb_ids: list[int] | None = None
    ) -> list[Document]:
        search_kwargs: dict = {"k": k}
        if filter_tmdb_ids:
            search_kwargs["filter"] = {"tmdb_id": {"$in": filter_tmdb_ids}}
        return self.review_store.similarity_search(query, **search_kwargs)
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_chroma_service.py -v
```

预期：PASS

- [ ] **Step 5: 提交**

```bash
git add backend/services/chroma_service.py tests/test_chroma_service.py
git commit -m "feat: 添加 ChromaDB 向量检索服务"
```

---

## Task 6: 数据初始化脚本

> **参考技能:** `langchain-rag`（embedding 存储部分）

**Files:**
- Create: `backend/scripts/seed_data.py`

- [ ] **Step 1: 实现 `backend/scripts/seed_data.py`**

```python
# backend/scripts/seed_data.py
"""
数据初始化脚本：从 TMDB 拉取电影数据，写入 Neo4j 图谱和 ChromaDB 向量库。
运行方式: uv run python -m backend.scripts.seed_data
"""
import asyncio

from backend.config import Settings
from backend.services.tmdb_service import TMDBService
from backend.services.neo4j_service import Neo4jService
from backend.services.chroma_service import ChromaService
from backend.services.llm_service import create_embeddings


async def seed(pages: int = 5):
    settings = Settings()
    tmdb = TMDBService(api_key=settings.tmdb_api_key)
    neo4j = Neo4jService(uri=settings.neo4j_uri, user=settings.neo4j_user, password=settings.neo4j_password)
    embeddings = create_embeddings(settings)
    chroma = ChromaService(persist_directory="./chroma_db", embeddings=embeddings)

    print(f"正在从 TMDB 拉取 {pages} 页热门电影...")
    raw_movies = await tmdb.fetch_popular_movies(pages=pages)
    print(f"拉取到 {len(raw_movies)} 部电影")

    all_movies = []
    for i, raw in enumerate(raw_movies):
        tmdb_id = raw["id"]
        print(f"[{i+1}/{len(raw_movies)}] 处理: {raw.get('title', 'Unknown')}")

        # 拉取详情和演职人员
        detail = await tmdb.fetch_movie_detail(tmdb_id)
        credits = await tmdb.fetch_movie_credits(tmdb_id)
        reviews = await tmdb.fetch_movie_reviews(tmdb_id)

        movie = tmdb.parse_movie(detail)
        parsed_credits = tmdb.parse_credits(credits)
        all_movies.append(movie)

        # 写入 Neo4j
        cypher, params = Neo4jService.build_merge_movie_cypher(movie)
        await neo4j.run_query(cypher, params)

        for director in parsed_credits["directors"]:
            c, p = Neo4jService.build_merge_person_cypher(director)
            await neo4j.run_query(c, p)
            c, p = Neo4jService.build_directed_by_cypher(tmdb_id, director["tmdb_id"])
            await neo4j.run_query(c, p)

        for actor in parsed_credits["actors"]:
            c, p = Neo4jService.build_merge_person_cypher(actor)
            await neo4j.run_query(c, p)
            c, p = Neo4jService.build_acted_by_cypher(tmdb_id, actor["tmdb_id"])
            await neo4j.run_query(c, p)

        for genre in movie["genres"]:
            c, p = Neo4jService.build_has_genre_cypher(tmdb_id, genre)
            await neo4j.run_query(c, p)

        # 写入 ChromaDB 影评
        if reviews:
            chroma.add_movie_reviews(tmdb_id, movie["title"], reviews)

        # TMDB API 限流
        await asyncio.sleep(0.25)

    # 批量写入 overview
    print("正在写入 ChromaDB overview 向量...")
    chroma.add_movie_overviews(all_movies)

    print(f"完成！共处理 {len(all_movies)} 部电影")
    await tmdb.close()
    await neo4j.close()


if __name__ == "__main__":
    asyncio.run(seed())
```

- [ ] **Step 2: 手动验证（需要真实 API key 和 docker 服务运行中）**

```bash
cd /Users/veko/code/agent_learn/movie_agent
cp .env.example .env
# 编辑 .env 填入真实 key
uv run python -m backend.scripts.seed_data
```

预期：看到逐部电影处理的日志，最终输出 "完成！共处理 X 部电影"

- [ ] **Step 3: 提交**

```bash
git add backend/scripts/seed_data.py
git commit -m "feat: 添加数据初始化脚本（TMDB → Neo4j + ChromaDB）"
```

---

## Task 7: LangGraph State 定义

> **参考技能:** `langgraph-fundamentals`（State 与 Reducer）

**Files:**
- Create: `backend/graph/state.py`
- Create: `tests/test_state.py`

- [ ] **Step 1: 编写 State 测试**

```python
# tests/test_state.py
from backend.graph.state import MovieAgentState


def test_state_has_required_fields():
    state = MovieAgentState(
        messages=[],
        intent="",
        query="",
        entities=[],
        graph_results=[],
        rag_results=[],
        recommendations=[],
        context_cache={},
    )
    assert state["messages"] == []
    assert state["intent"] == ""
    assert state["context_cache"] == {}


def test_state_messages_type_annotation():
    """验证 messages 字段有 reducer 注解。"""
    import typing
    hints = typing.get_type_hints(MovieAgentState, include_extras=True)
    messages_hint = hints["messages"]
    # Annotated 类型应该有 __metadata__
    assert hasattr(messages_hint, "__metadata__"), "messages 缺少 Annotated reducer"


def test_state_graph_results_type_annotation():
    """验证 graph_results 字段有 reducer 注解。"""
    import typing
    hints = typing.get_type_hints(MovieAgentState, include_extras=True)
    hint = hints["graph_results"]
    assert hasattr(hint, "__metadata__"), "graph_results 缺少 Annotated reducer"
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_state.py -v
```

预期：FAIL

- [ ] **Step 3: 实现 `backend/graph/state.py`**

```python
# backend/graph/state.py
from typing import Annotated
from typing_extensions import TypedDict
import operator


class MovieAgentState(TypedDict):
    """Movie Agent 的共享状态。

    带 Annotated[list, operator.add] 的字段在多节点/并行节点中累加。
    其余字段每轮覆盖。
    """
    messages: Annotated[list, operator.add]
    intent: str
    query: str
    entities: list
    graph_results: Annotated[list, operator.add]
    rag_results: Annotated[list, operator.add]
    recommendations: list
    context_cache: dict
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_state.py -v
```

预期：PASS

- [ ] **Step 5: 提交**

```bash
git add backend/graph/state.py tests/test_state.py
git commit -m "feat: 定义 MovieAgentState（带 reducer 的 LangGraph 状态）"
```

---

## Task 8: entity_extract 节点

> **参考技能:** `langgraph-fundamentals`（节点函数签名）, `langchain-fundamentals`（structured output）

**Files:**
- Create: `backend/graph/nodes/entity_extract.py`
- Create: `tests/test_entity_extract.py`

- [ ] **Step 1: 编写实体提取节点测试**

```python
# tests/test_entity_extract.py
import pytest
from unittest.mock import MagicMock, AsyncMock
from backend.graph.nodes.entity_extract import entity_extract, ExtractedEntities


def test_extracted_entities_schema():
    entities = ExtractedEntities(
        movies=["盗梦空间", "星际穿越"],
        persons=["诺兰"],
        genres=["科幻"],
    )
    assert len(entities.movies) == 2
    assert entities.persons == ["诺兰"]


@pytest.mark.asyncio
async def test_entity_extract_node():
    mock_llm = MagicMock()
    mock_structured = MagicMock()
    mock_structured.ainvoke = AsyncMock(return_value=ExtractedEntities(
        movies=["盗梦空间"],
        persons=[],
        genres=[],
    ))
    mock_llm.with_structured_output.return_value = mock_structured

    state = {
        "messages": [{"role": "user", "content": "推荐类似盗梦空间的电影"}],
        "query": "推荐类似盗梦空间的电影",
        "entities": [],
        "graph_results": [],
        "rag_results": [],
    }

    result = await entity_extract(state, llm=mock_llm)
    assert result["entities"] == [{"type": "movie", "name": "盗梦空间"}]
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_entity_extract.py -v
```

预期：FAIL

- [ ] **Step 3: 实现 `backend/graph/nodes/entity_extract.py`**

```python
# backend/graph/nodes/entity_extract.py
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI


class ExtractedEntities(BaseModel):
    """从用户输入中提取的实体。"""
    movies: list[str] = Field(default_factory=list, description="电影名称列表")
    persons: list[str] = Field(default_factory=list, description="人物名称列表")
    genres: list[str] = Field(default_factory=list, description="电影类型列表")


EXTRACT_PROMPT = """从用户的输入中提取以下实体：
- movies: 提到的电影名称
- persons: 提到的导演、演员等人物名称
- genres: 提到的电影类型（如科幻、动作、剧情等）

用户输入: {query}"""


async def entity_extract(state: dict, llm: ChatOpenAI | None = None) -> dict:
    query = state["query"]
    structured_llm = llm.with_structured_output(ExtractedEntities)
    result = await structured_llm.ainvoke(EXTRACT_PROMPT.format(query=query))

    entities = []
    for name in result.movies:
        entities.append({"type": "movie", "name": name})
    for name in result.persons:
        entities.append({"type": "person", "name": name})
    for name in result.genres:
        entities.append({"type": "genre", "name": name})

    return {"entities": entities}
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_entity_extract.py -v
```

预期：PASS

- [ ] **Step 5: 提交**

```bash
git add backend/graph/nodes/entity_extract.py tests/test_entity_extract.py
git commit -m "feat: 添加 entity_extract 实体提取节点"
```

---

## Task 9: intent_router 节点

> **参考技能:** `langgraph-fundamentals`（Command 路由）, `langchain-fundamentals`（structured output）

**Files:**
- Create: `backend/graph/nodes/intent_router.py`
- Create: `tests/test_intent_router.py`

- [ ] **Step 1: 编写意图路由测试**

```python
# tests/test_intent_router.py
import pytest
from unittest.mock import MagicMock, AsyncMock
from langgraph.types import Command
from backend.graph.nodes.intent_router import intent_router, ClassifiedIntent


@pytest.mark.asyncio
async def test_route_recommend():
    mock_llm = MagicMock()
    mock_structured = MagicMock()
    mock_structured.ainvoke = AsyncMock(return_value=ClassifiedIntent(intent="recommend"))
    mock_llm.with_structured_output.return_value = mock_structured

    state = {
        "messages": [{"role": "user", "content": "推荐类似盗梦空间的电影"}],
        "query": "推荐类似盗梦空间的电影",
        "context_cache": {},
    }

    result = await intent_router(state, llm=mock_llm)
    assert isinstance(result, Command)
    assert result.goto == "graph_node"
    assert result.update["intent"] == "recommend"


@pytest.mark.asyncio
async def test_route_followup_with_cache():
    mock_llm = MagicMock()
    mock_structured = MagicMock()
    mock_structured.ainvoke = AsyncMock(return_value=ClassifiedIntent(intent="followup"))
    mock_llm.with_structured_output.return_value = mock_structured

    state = {
        "messages": [{"role": "user", "content": "第一部详细说说"}],
        "query": "第一部详细说说",
        "context_cache": {"last_recommendations": [{"title": "星际穿越"}]},
    }

    result = await intent_router(state, llm=mock_llm)
    assert isinstance(result, Command)
    assert result.goto == "followup_node"


@pytest.mark.asyncio
async def test_route_relationship():
    mock_llm = MagicMock()
    mock_structured = MagicMock()
    mock_structured.ainvoke = AsyncMock(return_value=ClassifiedIntent(intent="relationship"))
    mock_llm.with_structured_output.return_value = mock_structured

    state = {
        "messages": [{"role": "user", "content": "诺兰和小李子合作过吗"}],
        "query": "诺兰和小李子合作过吗",
        "context_cache": {},
    }

    result = await intent_router(state, llm=mock_llm)
    assert isinstance(result, Command)
    assert result.goto == "graph_node"
    assert result.update["intent"] == "relationship"
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_intent_router.py -v
```

预期：FAIL

- [ ] **Step 3: 实现 `backend/graph/nodes/intent_router.py`**

```python
# backend/graph/nodes/intent_router.py
from typing import Literal

from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langgraph.types import Command


class ClassifiedIntent(BaseModel):
    """用户意图分类结果。"""
    intent: Literal["recommend", "relationship", "compare", "explore", "followup", "chitchat"] = Field(
        description="用户意图类别"
    )


CLASSIFY_PROMPT = """根据用户输入和对话历史，判断用户的意图类别：

- recommend: 推荐电影（"推荐类似XX的电影"、"有没有好看的科幻片"）
- relationship: 人物关系查询（"这两人合作过吗"、"XX的御用演员"）
- compare: 对比分析（"XX和YY哪个好看"、"对比一下这两部"）
- explore: 类型探索（"科幻片入门"、"诺兰的作品推荐观影顺序"）
- followup: 追问上一轮结果（"第一部详细说说"、"有没有更轻松的"）
- chitchat: 闲聊

用户输入: {query}
对话历史: {history}"""


INTENT_TO_NODE = {
    "recommend": "graph_node",
    "relationship": "graph_node",
    "compare": "graph_node",
    "explore": "graph_node",
    "followup": "followup_node",
    "chitchat": "response_node",
}


async def intent_router(
    state: dict, llm: ChatOpenAI | None = None
) -> Command[Literal["graph_node", "followup_node", "response_node"]]:
    query = state["query"]
    context_cache = state.get("context_cache", {})
    history = state.get("messages", [])[-5:]  # 最近 5 条消息

    structured_llm = llm.with_structured_output(ClassifiedIntent)
    result = await structured_llm.ainvoke(
        CLASSIFY_PROMPT.format(query=query, history=history)
    )

    intent = result.intent

    # followup 需要有上下文缓存才生效，否则降级为 recommend
    if intent == "followup" and not context_cache:
        intent = "recommend"

    goto = INTENT_TO_NODE[intent]
    return Command(update={"intent": intent}, goto=goto)
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_intent_router.py -v
```

预期：PASS

- [ ] **Step 5: 提交**

```bash
git add backend/graph/nodes/intent_router.py tests/test_intent_router.py
git commit -m "feat: 添加 intent_router 意图路由节点（Command 模式）"
```

---

## Task 10: graph_node（Neo4j 查询节点）

> **参考技能:** `langgraph-fundamentals`（Send 并行）

**Files:**
- Create: `backend/graph/nodes/graph_node.py`
- Create: `tests/test_graph_node.py`

- [ ] **Step 1: 编写图谱查询节点测试**

```python
# tests/test_graph_node.py
import pytest
from unittest.mock import AsyncMock
from backend.graph.nodes.graph_node import graph_node


@pytest.mark.asyncio
async def test_graph_node_recommend():
    mock_neo4j = AsyncMock()
    mock_neo4j.run_query.return_value = [
        {"tmdb_id": 27205, "title": "盗梦空间", "rating": 8.4, "shared_director": "Christopher Nolan"},
    ]

    state = {
        "intent": "recommend",
        "entities": [{"type": "movie", "name": "星际穿越"}],
        "query": "推荐类似星际穿越的电影",
        "graph_results": [],
    }

    result = await graph_node(state, neo4j_service=mock_neo4j)
    assert len(result["graph_results"]) > 0
    assert result["graph_results"][0]["tmdb_id"] == 27205


@pytest.mark.asyncio
async def test_graph_node_relationship():
    mock_neo4j = AsyncMock()
    mock_neo4j.run_query.return_value = [
        {"movie": "盗梦空间", "tmdb_id": 27205},
        {"movie": "星际穿越", "tmdb_id": 157336},
    ]

    state = {
        "intent": "relationship",
        "entities": [
            {"type": "person", "name": "诺兰"},
            {"type": "person", "name": "小李子"},
        ],
        "query": "诺兰和小李子合作过吗",
        "graph_results": [],
    }

    result = await graph_node(state, neo4j_service=mock_neo4j)
    assert len(result["graph_results"]) == 2
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_graph_node.py -v
```

预期：FAIL

- [ ] **Step 3: 实现 `backend/graph/nodes/graph_node.py`**

```python
# backend/graph/nodes/graph_node.py
from backend.services.neo4j_service import Neo4jService


async def graph_node(state: dict, neo4j_service: Neo4jService | None = None) -> dict:
    intent = state["intent"]
    entities = state.get("entities", [])

    if intent == "recommend":
        return await _handle_recommend(entities, neo4j_service)
    elif intent == "relationship":
        return await _handle_relationship(entities, neo4j_service)
    elif intent == "compare":
        return await _handle_recommend(entities, neo4j_service)  # 复用推荐逻辑拉取数据
    elif intent == "explore":
        return await _handle_explore(entities, neo4j_service)
    else:
        return {"graph_results": []}


async def _handle_recommend(entities: list[dict], neo4j: Neo4jService) -> dict:
    movie_names = [e["name"] for e in entities if e["type"] == "movie"]
    if not movie_names:
        return {"graph_results": []}

    # 先通过名字查 tmdb_id
    tmdb_ids = []
    for name in movie_names:
        results = await neo4j.run_query(
            "MATCH (m:Movie) WHERE m.title CONTAINS $name RETURN m.tmdb_id AS tmdb_id LIMIT 1",
            {"name": name},
        )
        if results:
            tmdb_ids.append(results[0]["tmdb_id"])

    if not tmdb_ids:
        return {"graph_results": []}

    # 按导演查找相似
    cypher, params = Neo4jService.build_find_similar_cypher(tmdb_ids, strategy="director")
    director_results = await neo4j.run_query(cypher, params)

    # 按类型查找相似
    cypher, params = Neo4jService.build_find_similar_cypher(tmdb_ids, strategy="genre")
    genre_results = await neo4j.run_query(cypher, params)

    # 合并去重
    seen = set()
    combined = []
    for r in director_results + genre_results:
        if r["tmdb_id"] not in seen:
            seen.add(r["tmdb_id"])
            combined.append(r)

    return {"graph_results": combined}


async def _handle_relationship(entities: list[dict], neo4j: Neo4jService) -> dict:
    persons = [e["name"] for e in entities if e["type"] == "person"]
    if len(persons) >= 2:
        cypher, params = Neo4jService.build_relationship_query_cypher(persons[0], persons[1])
        results = await neo4j.run_query(cypher, params)
        return {"graph_results": results}
    return {"graph_results": []}


async def _handle_explore(entities: list[dict], neo4j: Neo4jService) -> dict:
    genres = [e["name"] for e in entities if e["type"] == "genre"]
    if genres:
        cypher, params = Neo4jService.build_explore_genre_cypher(genres[0])
        results = await neo4j.run_query(cypher, params)
        return {"graph_results": results}
    return {"graph_results": []}
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_graph_node.py -v
```

预期：PASS

- [ ] **Step 5: 提交**

```bash
git add backend/graph/nodes/graph_node.py tests/test_graph_node.py
git commit -m "feat: 添加 graph_node Neo4j 图谱查询节点"
```

---

## Task 11: rag_node（向量检索节点）

> **参考技能:** `langchain-rag`（similarity search, metadata filter）

**Files:**
- Create: `backend/graph/nodes/rag_node.py`
- Create: `tests/test_rag_node.py`

- [ ] **Step 1: 编写 RAG 检索节点测试**

```python
# tests/test_rag_node.py
import pytest
from unittest.mock import MagicMock
from langchain_core.documents import Document
from backend.graph.nodes.rag_node import rag_node


@pytest.mark.asyncio
async def test_rag_node_recommend():
    mock_chroma = MagicMock()
    mock_chroma.search_similar.return_value = [
        Document(page_content="A mind-bending thriller...", metadata={"tmdb_id": 27205, "title": "盗梦空间"}),
    ]
    mock_chroma.search_reviews.return_value = []

    state = {
        "intent": "recommend",
        "query": "烧脑科幻电影",
        "graph_results": [{"tmdb_id": 27205}, {"tmdb_id": 157336}],
        "rag_results": [],
    }

    result = await rag_node(state, chroma_service=mock_chroma)
    assert len(result["rag_results"]) > 0
    assert result["rag_results"][0]["tmdb_id"] == 27205


@pytest.mark.asyncio
async def test_rag_node_empty_graph_results():
    mock_chroma = MagicMock()
    mock_chroma.search_similar.return_value = [
        Document(page_content="Something...", metadata={"tmdb_id": 100, "title": "Test"}),
    ]
    mock_chroma.search_reviews.return_value = []

    state = {
        "intent": "recommend",
        "query": "好看的电影",
        "graph_results": [],
        "rag_results": [],
    }

    result = await rag_node(state, chroma_service=mock_chroma)
    # 没有图谱结果时，不做 filter，全量检索
    assert len(result["rag_results"]) > 0
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_rag_node.py -v
```

预期：FAIL

- [ ] **Step 3: 实现 `backend/graph/nodes/rag_node.py`**

```python
# backend/graph/nodes/rag_node.py
from backend.services.chroma_service import ChromaService


async def rag_node(state: dict, chroma_service: ChromaService | None = None) -> dict:
    query = state["query"]
    intent = state["intent"]
    graph_results = state.get("graph_results", [])

    # 如果图谱已返回候选集，在候选集范围内做 RAG
    filter_ids = [r["tmdb_id"] for r in graph_results if "tmdb_id" in r] or None

    # overview 相似度检索
    overview_docs = chroma_service.search_similar(
        query=query, k=10, filter_tmdb_ids=filter_ids
    )

    # 影评检索（补充风格匹配）
    review_docs = chroma_service.search_reviews(
        query=query, k=5, filter_tmdb_ids=filter_ids
    )

    rag_results = []
    seen = set()
    for doc in overview_docs:
        tmdb_id = doc.metadata["tmdb_id"]
        if tmdb_id not in seen:
            seen.add(tmdb_id)
            rag_results.append({
                "tmdb_id": tmdb_id,
                "title": doc.metadata.get("title", ""),
                "matched_content": doc.page_content[:200],
                "source": "overview",
            })

    for doc in review_docs:
        tmdb_id = doc.metadata["tmdb_id"]
        rag_results.append({
            "tmdb_id": tmdb_id,
            "title": doc.metadata.get("title", ""),
            "matched_content": doc.page_content[:200],
            "source": "review",
        })

    return {"rag_results": rag_results}
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_rag_node.py -v
```

预期：PASS

- [ ] **Step 5: 提交**

```bash
git add backend/graph/nodes/rag_node.py tests/test_rag_node.py
git commit -m "feat: 添加 rag_node 向量检索节点"
```

---

## Task 12: followup_node 和 response_node

> **参考技能:** `langgraph-fundamentals`（get_stream_writer）, `langgraph-persistence`（context_cache）

**Files:**
- Create: `backend/graph/nodes/followup_node.py`
- Create: `backend/graph/nodes/response_node.py`
- Create: `tests/test_followup_node.py`
- Create: `tests/test_response_node.py`

- [ ] **Step 1: 编写 followup_node 测试**

```python
# tests/test_followup_node.py
import pytest
from unittest.mock import MagicMock, AsyncMock
from backend.graph.nodes.followup_node import followup_node


@pytest.mark.asyncio
async def test_followup_filters_by_context():
    mock_neo4j = AsyncMock()
    mock_chroma = MagicMock()
    mock_chroma.search_similar.return_value = []

    state = {
        "query": "有没有更轻松的",
        "intent": "followup",
        "entities": [],
        "context_cache": {
            "last_recommendations": [
                {"tmdb_id": 27205, "title": "盗梦空间"},
                {"tmdb_id": 157336, "title": "星际穿越"},
            ],
            "last_query": "推荐科幻电影",
        },
        "graph_results": [],
        "rag_results": [],
    }

    result = await followup_node(state, chroma_service=mock_chroma)
    assert "rag_results" in result
```

- [ ] **Step 2: 实现 `backend/graph/nodes/followup_node.py`**

```python
# backend/graph/nodes/followup_node.py
from backend.services.chroma_service import ChromaService


async def followup_node(state: dict, chroma_service: ChromaService | None = None) -> dict:
    """基于上轮 context_cache 做增量查询。"""
    query = state["query"]
    context_cache = state.get("context_cache", {})
    last_recs = context_cache.get("last_recommendations", [])

    if not last_recs:
        return {"rag_results": [], "graph_results": []}

    # 在上轮推荐的候选集中做 RAG 筛选
    filter_ids = [r["tmdb_id"] for r in last_recs if "tmdb_id" in r]
    docs = chroma_service.search_similar(
        query=query, k=5, filter_tmdb_ids=filter_ids or None,
    )

    rag_results = [
        {
            "tmdb_id": doc.metadata["tmdb_id"],
            "title": doc.metadata.get("title", ""),
            "matched_content": doc.page_content[:200],
            "source": "followup",
        }
        for doc in docs
    ]

    return {"rag_results": rag_results}
```

- [ ] **Step 3: 编写 response_node 测试**

```python
# tests/test_response_node.py
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from backend.graph.nodes.response_node import response_node


@pytest.mark.asyncio
async def test_response_node_generates_reply():
    mock_llm = MagicMock()
    mock_llm.ainvoke = AsyncMock(return_value=MagicMock(content="推荐《星际穿越》，和盗梦空间同为诺兰导演作品。"))

    state = {
        "intent": "recommend",
        "query": "推荐类似盗梦空间的电影",
        "messages": [{"role": "user", "content": "推荐类似盗梦空间的电影"}],
        "graph_results": [{"tmdb_id": 157336, "title": "星际穿越", "rating": 8.6}],
        "rag_results": [{"tmdb_id": 157336, "title": "星际穿越", "matched_content": "Epic sci-fi...", "source": "overview"}],
        "recommendations": [],
        "context_cache": {},
    }

    result = await response_node(state, llm=mock_llm)
    assert "recommendations" in result
    assert "context_cache" in result
    assert len(result["messages"]) == 1  # AI 回复
    assert result["context_cache"]["last_recommendations"] == result["recommendations"]
```

- [ ] **Step 4: 实现 `backend/graph/nodes/response_node.py`**

```python
# backend/graph/nodes/response_node.py
from langchain_openai import ChatOpenAI


RESPONSE_PROMPT = """你是一个电影推荐助手。根据以下信息生成自然语言回答。

用户问题: {query}
意图: {intent}

图谱查询结果:
{graph_results}

RAG 检索结果:
{rag_results}

要求:
- 用中文回答
- 推荐时说明推荐理由（图谱关联 / 风格相似）
- 对比分析时多维度展示差异
- 如果没有结果，礼貌说明"""


async def response_node(state: dict, llm: ChatOpenAI | None = None) -> dict:
    query = state["query"]
    intent = state["intent"]
    graph_results = state.get("graph_results", [])
    rag_results = state.get("rag_results", [])

    prompt = RESPONSE_PROMPT.format(
        query=query,
        intent=intent,
        graph_results=_format_results(graph_results),
        rag_results=_format_results(rag_results),
    )

    response = await llm.ainvoke(prompt)
    reply = response.content

    # 构建推荐列表（去重合并图谱和 RAG 结果）
    seen = set()
    recommendations = []
    for r in graph_results + rag_results:
        tmdb_id = r.get("tmdb_id")
        if tmdb_id and tmdb_id not in seen:
            seen.add(tmdb_id)
            recommendations.append(r)

    # 更新上下文缓存
    context_cache = {
        "last_recommendations": recommendations[:10],
        "last_query": query,
        "last_intent": intent,
    }

    return {
        "messages": [{"role": "assistant", "content": reply}],
        "recommendations": recommendations,
        "context_cache": context_cache,
    }


def _format_results(results: list[dict]) -> str:
    if not results:
        return "（无结果）"
    lines = []
    for r in results[:10]:
        title = r.get("title", r.get("movie", "未知"))
        rating = r.get("rating", "")
        content = r.get("matched_content", "")
        line = f"- {title}"
        if rating:
            line += f" (评分: {rating})"
        if content:
            line += f" | {content[:100]}"
        lines.append(line)
    return "\n".join(lines)
```

- [ ] **Step 5: 运行所有测试**

```bash
uv run pytest tests/test_followup_node.py tests/test_response_node.py -v
```

预期：PASS

- [ ] **Step 6: 提交**

```bash
git add backend/graph/nodes/followup_node.py backend/graph/nodes/response_node.py tests/test_followup_node.py tests/test_response_node.py
git commit -m "feat: 添加 followup_node 和 response_node"
```

---

## Task 13: LangGraph Workflow 组装

> **参考技能:** `langgraph-fundamentals`（StateGraph, compile, edges）, `langgraph-persistence`（PostgresSaver, checkpointer）

**Files:**
- Create: `backend/graph/workflow.py`
- Create: `tests/test_workflow.py`

- [ ] **Step 1: 编写 workflow 组装测试**

```python
# tests/test_workflow.py
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from langgraph.graph import StateGraph


def test_workflow_builds_without_error():
    """验证 workflow 能成功构建和编译。"""
    from backend.graph.workflow import build_workflow

    mock_llm = MagicMock()
    mock_neo4j = AsyncMock()
    mock_chroma = MagicMock()

    graph = build_workflow(
        llm=mock_llm,
        neo4j_service=mock_neo4j,
        chroma_service=mock_chroma,
        checkpointer=None,
    )
    assert graph is not None


def test_workflow_has_expected_nodes():
    from backend.graph.workflow import build_workflow

    mock_llm = MagicMock()
    mock_neo4j = AsyncMock()
    mock_chroma = MagicMock()

    graph = build_workflow(
        llm=mock_llm,
        neo4j_service=mock_neo4j,
        chroma_service=mock_chroma,
        checkpointer=None,
    )
    # CompiledGraph 的 nodes 属性
    node_names = set(graph.nodes.keys())
    assert "entity_extract" in node_names
    assert "intent_router" in node_names
    assert "graph_node" in node_names
    assert "rag_node" in node_names
    assert "followup_node" in node_names
    assert "response_node" in node_names
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_workflow.py -v
```

预期：FAIL

- [ ] **Step 3: 实现 `backend/graph/workflow.py`**

```python
# backend/graph/workflow.py
from functools import partial

from langgraph.graph import StateGraph, START, END
from langgraph.types import RetryPolicy

from backend.graph.state import MovieAgentState
from backend.graph.nodes.entity_extract import entity_extract
from backend.graph.nodes.intent_router import intent_router
from backend.graph.nodes.graph_node import graph_node
from backend.graph.nodes.rag_node import rag_node
from backend.graph.nodes.followup_node import followup_node
from backend.graph.nodes.response_node import response_node


def build_workflow(llm, neo4j_service, chroma_service, checkpointer=None):
    """构建并编译 LangGraph workflow。"""
    retry = RetryPolicy(max_attempts=3)

    builder = StateGraph(MovieAgentState)

    # 注册节点，用 partial 注入依赖
    builder.add_node("entity_extract", partial(entity_extract, llm=llm))
    builder.add_node("intent_router", partial(intent_router, llm=llm))
    builder.add_node("graph_node", partial(graph_node, neo4j_service=neo4j_service), retry_policy=retry)
    builder.add_node("rag_node", partial(rag_node, chroma_service=chroma_service), retry_policy=retry)
    builder.add_node("followup_node", partial(followup_node, chroma_service=chroma_service))
    builder.add_node("response_node", partial(response_node, llm=llm))

    # 边定义
    builder.add_edge(START, "entity_extract")
    builder.add_edge("entity_extract", "intent_router")
    # intent_router 使用 Command 路由，不需要 add_conditional_edges
    # Command 可能路由到: graph_node, followup_node, response_node
    builder.add_edge("graph_node", "rag_node")
    builder.add_edge("rag_node", "response_node")
    builder.add_edge("followup_node", "response_node")
    builder.add_edge("response_node", END)

    return builder.compile(checkpointer=checkpointer)
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
uv run pytest tests/test_workflow.py -v
```

预期：PASS

- [ ] **Step 5: 提交**

```bash
git add backend/graph/workflow.py tests/test_workflow.py
git commit -m "feat: 组装 LangGraph workflow（StateGraph + Command 路由 + RetryPolicy）"
```

---

## Task 14: FastAPI 应用与 SSE 接口

> **参考技能:** `langgraph-fundamentals`（stream_mode="custom"）

**Files:**
- Create: `backend/main.py`
- Create: `backend/api/chat.py`
- Create: `tests/test_chat_api.py`

- [ ] **Step 1: 编写 API 测试**

```python
# tests/test_chat_api.py
import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.mark.asyncio
async def test_health_endpoint():
    from backend.main import create_app

    app = create_app()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"
```

- [ ] **Step 2: 运行测试，确认失败**

```bash
uv run pytest tests/test_chat_api.py -v
```

预期：FAIL

- [ ] **Step 3: 实现 `backend/api/chat.py`**

```python
# backend/api/chat.py
import json
import uuid

from fastapi import APIRouter, Request
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    thread_id: str | None = None


@router.post("/api/chat")
async def chat(request: Request, body: ChatRequest):
    """SSE 流式对话接口。"""
    graph = request.app.state.graph
    thread_id = body.thread_id or str(uuid.uuid4())

    config = {
        "configurable": {"thread_id": thread_id},
        "recursion_limit": 15,
    }

    input_state = {
        "messages": [{"role": "user", "content": body.message}],
        "query": body.message,
        "entities": [],
        "graph_results": [],
        "rag_results": [],
        "recommendations": [],
    }

    async def event_generator():
        try:
            async for chunk in graph.astream(input_state, config, stream_mode="updates"):
                for node_name, update in chunk.items():
                    if node_name == "response_node":
                        yield {
                            "event": "message",
                            "data": json.dumps({
                                "thread_id": thread_id,
                                "reply": update.get("messages", [{}])[-1].get("content", "") if update.get("messages") else "",
                                "recommendations": update.get("recommendations", []),
                                "sources": {
                                    "graph": update.get("graph_results", []),
                                    "rag": update.get("rag_results", []),
                                },
                            }, ensure_ascii=False),
                        }
            yield {"event": "done", "data": "{}"}
        except Exception as e:
            yield {"event": "error", "data": json.dumps({"error": str(e)})}

    return EventSourceResponse(event_generator())


@router.get("/api/health")
async def health():
    return {"status": "ok"}
```

- [ ] **Step 4: 实现 `backend/main.py`**

```python
# backend/main.py
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import Settings
from backend.api.chat import router
from backend.services.llm_service import create_llm, create_embeddings
from backend.services.neo4j_service import Neo4jService
from backend.services.chroma_service import ChromaService
from backend.graph.workflow import build_workflow


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # 初始化服务
        llm = create_llm(settings)
        embeddings = create_embeddings(settings)
        neo4j = Neo4jService(
            uri=settings.neo4j_uri,
            user=settings.neo4j_user,
            password=settings.neo4j_password,
        )
        chroma = ChromaService(
            persist_directory="./chroma_db",
            embeddings=embeddings,
        )

        # 构建 workflow（开发阶段用 InMemorySaver，生产用 PostgresSaver）
        from langgraph.checkpoint.memory import InMemorySaver
        checkpointer = InMemorySaver()

        graph = build_workflow(
            llm=llm,
            neo4j_service=neo4j,
            chroma_service=chroma,
            checkpointer=checkpointer,
        )

        app.state.graph = graph
        app.state.neo4j = neo4j

        yield

        await neo4j.close()

    app = FastAPI(title="Movie Agent", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(router)
    return app


app = create_app()
```

- [ ] **Step 5: 运行测试，确认通过**

```bash
uv run pytest tests/test_chat_api.py -v
```

预期：PASS

- [ ] **Step 6: 手动验证后端启动**

```bash
cd /Users/veko/code/agent_learn/movie_agent
uv run uvicorn backend.main:app --reload --port 8000
```

验证：访问 `http://localhost:8000/api/health` 返回 `{"status": "ok"}`

- [ ] **Step 7: 提交**

```bash
git add backend/main.py backend/api/chat.py tests/test_chat_api.py
git commit -m "feat: 添加 FastAPI 应用与 SSE 对话接口"
```

---

## Task 15: 前端项目初始化

> **参考技能:** `ui-ux-pro-max`

**Files:**
- Create: `frontend/` 目录结构

- [ ] **Step 1: 初始化 React 项目**

```bash
cd /Users/veko/code/agent_learn/movie_agent
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install
npm install tailwindcss @tailwindcss/vite
```

- [ ] **Step 2: 配置 Tailwind**

修改 `frontend/vite.config.ts`:

```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      '/api': 'http://localhost:8000',
    },
  },
})
```

修改 `frontend/src/index.css`:

```css
@import "tailwindcss";
```

- [ ] **Step 3: 创建 TypeScript 类型定义**

```typescript
// frontend/src/types/index.ts
export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  recommendations?: MovieRecommendation[]
  sources?: {
    graph: GraphResult[]
    rag: RagResult[]
  }
}

export interface MovieRecommendation {
  tmdb_id: number
  title: string
  rating?: number
  matched_content?: string
  source?: string
  shared_director?: string
  shared_genres?: number
}

export interface GraphResult {
  tmdb_id: number
  title: string
  rating?: number
  movie?: string
  shared_director?: string
}

export interface RagResult {
  tmdb_id: number
  title: string
  matched_content: string
  source: string
}

export interface ChatResponse {
  thread_id: string
  reply: string
  recommendations: MovieRecommendation[]
  sources: {
    graph: GraphResult[]
    rag: RagResult[]
  }
}
```

- [ ] **Step 4: 创建 SSE API 封装**

```typescript
// frontend/src/api/chat.ts
import type { ChatResponse } from '../types'

export async function sendMessage(
  message: string,
  threadId: string | null,
  onMessage: (data: ChatResponse) => void,
  onDone: () => void,
  onError: (error: string) => void,
) {
  const resp = await fetch('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, thread_id: threadId }),
  })

  if (!resp.ok) {
    onError(`HTTP ${resp.status}`)
    return
  }

  const reader = resp.body?.getReader()
  if (!reader) return

  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() || ''

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const data = line.slice(6)
        if (data === '{}') {
          onDone()
          continue
        }
        try {
          const parsed = JSON.parse(data) as ChatResponse
          onMessage(parsed)
        } catch {
          // 忽略解析失败
        }
      }
      if (line.startsWith('event: error')) {
        onError('Server error')
      }
    }
  }
}
```

- [ ] **Step 5: 提交**

```bash
cd /Users/veko/code/agent_learn/movie_agent
git add frontend/
git commit -m "feat: 初始化前端项目（React + TypeScript + Tailwind + SSE）"
```

---

## Task 16: 前端核心组件

> **参考技能:** `ui-ux-pro-max`

**Files:**
- Create: `frontend/src/hooks/useChat.ts`
- Create: `frontend/src/components/ChatPanel.tsx`
- Create: `frontend/src/components/MessageBubble.tsx`
- Create: `frontend/src/components/MovieCard.tsx`
- Create: `frontend/src/components/DetailPanel.tsx`
- Create: `frontend/src/App.tsx`

- [ ] **Step 1: 创建 useChat hook**

```typescript
// frontend/src/hooks/useChat.ts
import { useState, useCallback } from 'react'
import { sendMessage } from '../api/chat'
import type { ChatMessage, ChatResponse, MovieRecommendation } from '../types'

export function useChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [threadId, setThreadId] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [selectedMovie, setSelectedMovie] = useState<MovieRecommendation | null>(null)
  const [lastSources, setLastSources] = useState<ChatResponse['sources'] | null>(null)

  const send = useCallback(async (content: string) => {
    const userMsg: ChatMessage = { role: 'user', content }
    setMessages(prev => [...prev, userMsg])
    setIsLoading(true)

    await sendMessage(
      content,
      threadId,
      (data: ChatResponse) => {
        if (!threadId) setThreadId(data.thread_id)
        const assistantMsg: ChatMessage = {
          role: 'assistant',
          content: data.reply,
          recommendations: data.recommendations,
          sources: data.sources,
        }
        setMessages(prev => [...prev, assistantMsg])
        setLastSources(data.sources)
      },
      () => setIsLoading(false),
      (error: string) => {
        setMessages(prev => [...prev, { role: 'assistant', content: `错误: ${error}` }])
        setIsLoading(false)
      },
    )
  }, [threadId])

  const resetChat = useCallback(() => {
    setMessages([])
    setThreadId(null)
    setSelectedMovie(null)
    setLastSources(null)
  }, [])

  return { messages, isLoading, send, resetChat, selectedMovie, setSelectedMovie, lastSources }
}
```

- [ ] **Step 2: 创建 MessageBubble 组件**

```tsx
// frontend/src/components/MessageBubble.tsx
import type { ChatMessage } from '../types'
import { MovieCard } from './MovieCard'
import type { MovieRecommendation } from '../types'

interface Props {
  message: ChatMessage
  onSelectMovie: (movie: MovieRecommendation) => void
}

export function MessageBubble({ message, onSelectMovie }: Props) {
  const isUser = message.role === 'user'

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}>
      <div className={`max-w-[80%] rounded-lg px-4 py-3 ${
        isUser ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-900'
      }`}>
        <p className="whitespace-pre-wrap">{message.content}</p>
        {message.recommendations && message.recommendations.length > 0 && (
          <div className="mt-3 space-y-2">
            {message.recommendations.slice(0, 5).map((movie) => (
              <MovieCard
                key={movie.tmdb_id}
                movie={movie}
                onClick={() => onSelectMovie(movie)}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
```

- [ ] **Step 3: 创建 MovieCard 组件**

```tsx
// frontend/src/components/MovieCard.tsx
import type { MovieRecommendation } from '../types'

interface Props {
  movie: MovieRecommendation
  onClick: () => void
}

export function MovieCard({ movie, onClick }: Props) {
  return (
    <button
      onClick={onClick}
      className="w-full text-left p-3 bg-white rounded-lg border border-gray-200 hover:border-blue-400 hover:shadow-sm transition-all"
    >
      <div className="flex justify-between items-start">
        <span className="font-medium text-gray-900">{movie.title}</span>
        {movie.rating && (
          <span className="text-sm text-yellow-600 font-medium">{movie.rating}</span>
        )}
      </div>
      {movie.shared_director && (
        <p className="text-xs text-gray-500 mt-1">同导演: {movie.shared_director}</p>
      )}
      {movie.matched_content && (
        <p className="text-xs text-gray-400 mt-1 line-clamp-2">{movie.matched_content}</p>
      )}
    </button>
  )
}
```

- [ ] **Step 4: 创建 DetailPanel 组件**

```tsx
// frontend/src/components/DetailPanel.tsx
import type { MovieRecommendation, ChatResponse } from '../types'

interface Props {
  movie: MovieRecommendation | null
  sources: ChatResponse['sources'] | null
}

export function DetailPanel({ movie, sources }: Props) {
  if (!movie) {
    return (
      <div className="flex items-center justify-center h-full text-gray-400">
        <p>点击左侧电影卡片查看详情</p>
      </div>
    )
  }

  const graphSource = sources?.graph.find(g => g.tmdb_id === movie.tmdb_id)
  const ragSources = sources?.rag.filter(r => r.tmdb_id === movie.tmdb_id) || []

  return (
    <div className="p-6 space-y-4">
      <h2 className="text-xl font-bold text-gray-900">{movie.title}</h2>
      {movie.rating && (
        <p className="text-yellow-600 font-medium">评分: {movie.rating}</p>
      )}

      {graphSource && (
        <div>
          <h3 className="text-sm font-semibold text-gray-600 mb-1">图谱关联</h3>
          <div className="bg-blue-50 rounded p-3 text-sm">
            {graphSource.shared_director && <p>同导演: {graphSource.shared_director}</p>}
          </div>
        </div>
      )}

      {ragSources.length > 0 && (
        <div>
          <h3 className="text-sm font-semibold text-gray-600 mb-1">影评匹配</h3>
          <div className="space-y-2">
            {ragSources.map((r, i) => (
              <div key={i} className="bg-green-50 rounded p-3 text-sm">
                <p className="text-gray-700">{r.matched_content}</p>
                <p className="text-xs text-gray-400 mt-1">来源: {r.source}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
```

- [ ] **Step 5: 创建 ChatPanel 组件**

```tsx
// frontend/src/components/ChatPanel.tsx
import { useState, useRef, useEffect } from 'react'
import { MessageBubble } from './MessageBubble'
import type { ChatMessage, MovieRecommendation } from '../types'

interface Props {
  messages: ChatMessage[]
  isLoading: boolean
  onSend: (message: string) => void
  onSelectMovie: (movie: MovieRecommendation) => void
}

export function ChatPanel({ messages, isLoading, onSend, onSelectMovie }: Props) {
  const [input, setInput] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim() || isLoading) return
    onSend(input.trim())
    setInput('')
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-y-auto p-4">
        {messages.length === 0 && (
          <div className="flex items-center justify-center h-full text-gray-400">
            <p>试试问: "推荐类似盗梦空间的电影"</p>
          </div>
        )}
        {messages.map((msg, i) => (
          <MessageBubble key={i} message={msg} onSelectMovie={onSelectMovie} />
        ))}
        {isLoading && (
          <div className="flex justify-start mb-4">
            <div className="bg-gray-100 rounded-lg px-4 py-3 text-gray-500">思考中...</div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSubmit} className="border-t p-4 flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="输入消息..."
          className="flex-1 rounded-lg border border-gray-300 px-4 py-2 focus:outline-none focus:border-blue-500"
          disabled={isLoading}
        />
        <button
          type="submit"
          disabled={isLoading || !input.trim()}
          className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          发送
        </button>
      </form>
    </div>
  )
}
```

- [ ] **Step 6: 组装 App.tsx**

```tsx
// frontend/src/App.tsx
import { useChat } from './hooks/useChat'
import { ChatPanel } from './components/ChatPanel'
import { DetailPanel } from './components/DetailPanel'

export default function App() {
  const { messages, isLoading, send, resetChat, selectedMovie, setSelectedMovie, lastSources } = useChat()

  return (
    <div className="h-screen flex flex-col bg-white">
      <header className="border-b px-6 py-3 flex justify-between items-center">
        <h1 className="text-lg font-bold text-gray-900">Movie Agent</h1>
        <button
          onClick={resetChat}
          className="text-sm text-gray-500 hover:text-gray-700"
        >
          新对话
        </button>
      </header>

      <div className="flex-1 flex overflow-hidden">
        <div className="w-1/2 border-r">
          <ChatPanel
            messages={messages}
            isLoading={isLoading}
            onSend={send}
            onSelectMovie={setSelectedMovie}
          />
        </div>
        <div className="w-1/2">
          <DetailPanel movie={selectedMovie} sources={lastSources} />
        </div>
      </div>
    </div>
  )
}
```

- [ ] **Step 7: 更新 main.tsx 入口**

```tsx
// frontend/src/main.tsx
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
```

- [ ] **Step 8: 手动验证前端启动**

```bash
cd /Users/veko/code/agent_learn/movie_agent/frontend
npm run dev
```

验证：浏览器打开 `http://localhost:5173`，看到左右分栏布局

- [ ] **Step 9: 提交**

```bash
cd /Users/veko/code/agent_learn/movie_agent
git add frontend/src/
git commit -m "feat: 添加前端核心组件（ChatPanel + MovieCard + DetailPanel）"
```

---

## Task 17: 端到端验证与收尾

> **参考技能:** 无特定技能

**Files:**
- 无新文件，验证已有功能

- [ ] **Step 1: 确保基础设施运行**

```bash
cd /Users/veko/code/agent_learn/movie_agent
docker-compose up -d neo4j postgres
```

- [ ] **Step 2: 运行数据初始化**

```bash
uv run python -m backend.scripts.seed_data
```

预期：看到 "完成！共处理 X 部电影"

- [ ] **Step 3: 启动后端**

```bash
uv run uvicorn backend.main:app --reload --port 8000
```

- [ ] **Step 4: 启动前端**（新终端）

```bash
cd /Users/veko/code/agent_learn/movie_agent/frontend
npm run dev
```

- [ ] **Step 5: 端到端测试五个场景**

1. 打开 `http://localhost:5173`
2. 输入 "推荐类似盗梦空间的电影" → 验证推荐结果带图谱和 RAG 来源
3. 输入 "诺兰和小李子合作过吗" → 验证关系查询
4. 输入 "盗梦空间和星际穿越哪个好看" → 验证对比分析
5. 输入 "科幻片入门推荐" → 验证类型探索
6. 在推荐结果后输入 "第一部详细说说" → 验证多轮追问

- [ ] **Step 6: 运行所有测试**

```bash
cd /Users/veko/code/agent_learn/movie_agent
uv run pytest tests/ -v
```

预期：所有测试 PASS

- [ ] **Step 7: 最终提交**

```bash
git add -A
git commit -m "feat: 完成 Movie Agent MVP（RAG + Neo4j + LangGraph + React）"
```
