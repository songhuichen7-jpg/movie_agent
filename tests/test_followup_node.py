import pytest
from unittest.mock import MagicMock, AsyncMock
from backend.graph.nodes.followup_node import followup_node


@pytest.mark.asyncio
async def test_followup_filters_by_context():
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
