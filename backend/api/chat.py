# backend/api/chat.py
import json
import uuid

from fastapi import APIRouter, Request
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

from backend.services.neo4j_service import Neo4jService

router = APIRouter()

NODE_LABELS = {
    "entity_extract": "正在提取实体...",
    "intent_router": "正在分析意图...",
    "graph_node": "正在查询知识图谱...",
    "rag_node": "正在检索影评向量库...",
    "followup_node": "正在基于上轮结果追问...",
    "response_node": "正在生成回答...",
}


class ChatRequest(BaseModel):
    message: str
    thread_id: str | None = None


@router.post("/api/chat")
async def chat(request: Request, body: ChatRequest):
    """SSE 流式对话接口，带处理步骤 + LLM 流式输出。"""
    graph = request.app.state.graph
    llm = request.app.state.llm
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
        "prepared_prompt": "",
    }

    async def event_generator():
        collected_graph_results = []
        collected_rag_results = []
        prepared_prompt = ""
        recommendations = []

        try:
            # Phase 1: Run graph (entity → intent → graph/rag → response_node prepares data)
            async for chunk in graph.astream(input_state, config, stream_mode="updates"):
                for node_name, update in chunk.items():
                    step_data = {
                        "node": node_name,
                        "label": NODE_LABELS.get(node_name, node_name),
                    }

                    if node_name == "entity_extract":
                        entities = update.get("entities", [])
                        step_data["detail"] = f"提取到 {len(entities)} 个实体: {', '.join(e['name'] for e in entities)}" if entities else "未提取到实体"

                    elif node_name == "intent_router":
                        intent = update.get("intent", "")
                        intent_labels = {
                            "recommend": "个性化推荐",
                            "relationship": "人物关系查询",
                            "compare": "对比分析",
                            "explore": "类型探索",
                            "followup": "多轮追问",
                            "chitchat": "闲聊",
                        }
                        step_data["detail"] = f"意图: {intent_labels.get(intent, intent)}"

                    elif node_name == "graph_node":
                        results = update.get("graph_results", [])
                        collected_graph_results.extend(results)
                        step_data["detail"] = f"找到 {len(results)} 部相关电影" if results else "未找到图谱关联"

                    elif node_name in ("rag_node", "followup_node"):
                        results = update.get("rag_results", [])
                        collected_rag_results.extend(results)
                        step_data["detail"] = f"匹配到 {len(results)} 条相关内容" if results else "未找到相似内容"

                    elif node_name == "response_node":
                        prepared_prompt = update.get("prepared_prompt", "")
                        recommendations = update.get("recommendations", [])
                        step_data["detail"] = "准备完毕，正在生成..."

                    yield {
                        "event": "step",
                        "data": json.dumps(step_data, ensure_ascii=False),
                    }

            # Phase 2: Stream LLM response token by token
            full_reply = ""
            async for chunk in llm.astream(prepared_prompt):
                token = chunk.content
                if token:
                    full_reply += token
                    yield {
                        "event": "token",
                        "data": json.dumps({"text": token}, ensure_ascii=False),
                    }

            # Phase 3: Send final message with full data
            yield {
                "event": "message",
                "data": json.dumps({
                    "thread_id": thread_id,
                    "reply": full_reply,
                    "recommendations": recommendations,
                    "sources": {
                        "graph": collected_graph_results,
                        "rag": collected_rag_results,
                    },
                }, ensure_ascii=False),
            }

            yield {"event": "done", "data": "{}"}
        except Exception as e:
            yield {"event": "error", "data": json.dumps({"error": str(e)})}

    return EventSourceResponse(event_generator())


@router.get("/api/movie/{tmdb_id}")
async def movie_detail(request: Request, tmdb_id: int):
    """获取电影详情：剧情简介 + 导演 + 演员。"""
    neo4j: Neo4jService = request.app.state.neo4j

    movie_rows = await neo4j.run_query(
        "MATCH (m:Movie {tmdb_id: $id}) RETURN m.title AS title, m.overview AS overview, m.rating AS rating, m.poster_url AS poster_url",
        {"id": tmdb_id},
    )
    movie = movie_rows[0] if movie_rows else {}

    directors = await neo4j.run_query(
        "MATCH (m:Movie {tmdb_id: $id})-[:DIRECTED_BY]->(p:Person) RETURN p.name AS name",
        {"id": tmdb_id},
    )

    actors = await neo4j.run_query(
        "MATCH (m:Movie {tmdb_id: $id})-[:ACTED_BY]->(p:Person) RETURN p.name AS name LIMIT 6",
        {"id": tmdb_id},
    )

    genres = await neo4j.run_query(
        "MATCH (m:Movie {tmdb_id: $id})-[:HAS_GENRE]->(g:Genre) RETURN g.name AS name",
        {"id": tmdb_id},
    )

    return {
        "tmdb_id": tmdb_id,
        "title": movie.get("title", ""),
        "overview": movie.get("overview", ""),
        "rating": movie.get("rating"),
        "poster_url": movie.get("poster_url"),
        "directors": [d["name"] for d in directors],
        "actors": [a["name"] for a in actors],
        "genres": [g["name"] for g in genres],
    }


@router.get("/api/health")
async def health(request: Request):
    checks = {"api": "ok"}
    try:
        neo4j: Neo4jService = request.app.state.neo4j
        await neo4j.run_query("RETURN 1")
        checks["neo4j"] = "ok"
    except Exception as e:
        checks["neo4j"] = f"error: {e}"

    all_ok = all(v == "ok" for v in checks.values())
    return {"status": "ok" if all_ok else "degraded", "checks": checks}
