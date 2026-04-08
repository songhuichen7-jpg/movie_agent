from langchain_openai import ChatOpenAI

from backend.services.neo4j_service import Neo4jService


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


async def response_node(
    state: dict,
    llm: ChatOpenAI | None = None,
    neo4j_service: Neo4jService | None = None,
) -> dict:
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

    # 合并推荐列表（去重）
    seen = set()
    recommendations = []
    for r in graph_results + rag_results:
        tmdb_id = r.get("tmdb_id")
        if tmdb_id and tmdb_id not in seen:
            seen.add(tmdb_id)
            recommendations.append(dict(r))

    # 补充 poster_url：从 graph_results 建映射，缺的从 Neo4j 查
    poster_map = {r["tmdb_id"]: r["poster_url"] for r in graph_results if r.get("poster_url")}
    missing_ids = [r["tmdb_id"] for r in recommendations if not r.get("poster_url") and r["tmdb_id"] not in poster_map]

    if missing_ids and neo4j_service:
        rows = await neo4j_service.run_query(
            "MATCH (m:Movie) WHERE m.tmdb_id IN $ids RETURN m.tmdb_id AS tmdb_id, m.poster_url AS poster_url",
            {"ids": missing_ids},
        )
        for row in rows:
            if row.get("poster_url"):
                poster_map[row["tmdb_id"]] = row["poster_url"]

    for r in recommendations:
        if not r.get("poster_url") and r["tmdb_id"] in poster_map:
            r["poster_url"] = poster_map[r["tmdb_id"]]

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
