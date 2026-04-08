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

    seen = set()
    recommendations = []
    for r in graph_results + rag_results:
        tmdb_id = r.get("tmdb_id")
        if tmdb_id and tmdb_id not in seen:
            seen.add(tmdb_id)
            recommendations.append(r)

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
