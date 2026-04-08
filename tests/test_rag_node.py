# tests/test_rag_node.py
import pytest
from unittest.mock import MagicMock
from langchain_core.documents import Document
from backend.graph.nodes.rag_node import rag_node


@pytest.mark.asyncio
async def test_rag_node_recommend():
    mock_chroma = MagicMock()
    mock_chroma.search_similar.return_value = [
        Document(page_content="A mind-bending thriller...", metadata={"tmdb_id": 27205, "title": "盗梦空间"}),
    ]
    mock_chroma.search_reviews.return_value = []

    state = {
        "intent": "recommend",
        "query": "烧脑科幻电影",
        "graph_results": [{"tmdb_id": 27205}, {"tmdb_id": 157336}],
        "rag_results": [],
    }

    result = await rag_node(state, chroma_service=mock_chroma)
    assert len(result["rag_results"]) > 0
    assert result["rag_results"][0]["tmdb_id"] == 27205


@pytest.mark.asyncio
async def test_rag_node_empty_graph_results():
    mock_chroma = MagicMock()
    mock_chroma.search_similar.return_value = [
        Document(page_content="Something...", metadata={"tmdb_id": 100, "title": "Test"}),
    ]
    mock_chroma.search_reviews.return_value = []

    state = {
        "intent": "recommend",
        "query": "好看的电影",
        "graph_results": [],
        "rag_results": [],
    }

    result = await rag_node(state, chroma_service=mock_chroma)
    assert len(result["rag_results"]) > 0
