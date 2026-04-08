import pytest
from unittest.mock import MagicMock, AsyncMock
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
    assert len(result["messages"]) == 1
    assert result["context_cache"]["last_recommendations"] == result["recommendations"]
