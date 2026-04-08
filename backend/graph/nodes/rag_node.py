# backend/graph/nodes/rag_node.py
from backend.services.chroma_service import ChromaService


async def rag_node(state: dict, chroma_service: ChromaService | None = None) -> dict:
    query = state["query"]
    graph_results = state.get("graph_results", [])

    filter_ids = [r["tmdb_id"] for r in graph_results if "tmdb_id" in r] or None

    overview_docs = chroma_service.search_similar(
        query=query, k=10, filter_tmdb_ids=filter_ids
    )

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
