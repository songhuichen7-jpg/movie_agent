import pytest
from unittest.mock import AsyncMock
from backend.graph.nodes.response_node import response_node


@pytest.mark.asyncio
async def test_response_node_prepares_prompt_and_recommendations():
    state = {
        "intent": "recommend",
        "query": "推荐类似盗梦空间的电影",
        "messages": [{"role": "user", "content": "推荐类似盗梦空间的电影"}],
        "graph_results": [{"tmdb_id": 157336, "title": "星际穿越", "rating": 8.6}],
        "rag_results": [{"tmdb_id": 157336, "title": "星际穿越", "matched_content": "Epic sci-fi...", "source": "overview"}],
        "recommendations": [],
        "context_cache": {},
    }

    mock_neo4j = AsyncMock()
    mock_neo4j.run_query = AsyncMock(return_value=[
        {"tmdb_id": 157336, "poster_url": "https://image.tmdb.org/t/p/w500/test.jpg"}
    ])

    result = await response_node(state, neo4j_service=mock_neo4j)
    assert "prepared_prompt" in result
    assert "recommendations" in result
    assert "context_cache" in result
    assert "盗梦空间" in result["prepared_prompt"]
    assert len(result["recommendations"]) == 1
    assert result["context_cache"]["last_recommendations"] == result["recommendations"]
