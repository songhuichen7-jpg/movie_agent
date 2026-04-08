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
