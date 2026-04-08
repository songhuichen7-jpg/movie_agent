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

    mock_neo4j = AsyncMock()
    mock_neo4j.run_query = AsyncMock(return_value=[
        {"tmdb_id": 157336, "poster_url": "https://image.tmdb.org/t/p/w500/test.jpg"}
    ])

    result = await response_node(state, llm=mock_llm, neo4j_service=mock_neo4j)
    assert "recommendations" in result
    assert "context_cache" in result
    assert len(result["messages"]) == 1
    assert result["context_cache"]["last_recommendations"] == result["recommendations"]
