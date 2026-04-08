from backend.services.chroma_service import ChromaService


async def followup_node(state: dict, chroma_service: ChromaService | None = None) -> dict:
    """基于上轮 context_cache 做增量查询。"""
    query = state["query"]
    context_cache = state.get("context_cache", {})
    last_recs = context_cache.get("last_recommendations", [])

    if not last_recs:
        return {"rag_results": [], "graph_results": []}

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
