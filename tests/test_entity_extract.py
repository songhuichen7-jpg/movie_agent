# tests/test_entity_extract.py
import pytest
from unittest.mock import MagicMock, AsyncMock
from backend.graph.nodes.entity_extract import entity_extract, ExtractedEntities


def test_extracted_entities_schema():
    entities = ExtractedEntities(
        movies=["盗梦空间", "星际穿越"],
        persons=["诺兰"],
        genres=["科幻"],
    )
    assert len(entities.movies) == 2
    assert entities.persons == ["诺兰"]


@pytest.mark.asyncio
async def test_entity_extract_node():
    mock_llm = MagicMock()
    mock_structured = MagicMock()
    mock_structured.ainvoke = AsyncMock(return_value=ExtractedEntities(
        movies=["盗梦空间"],
        persons=[],
        genres=[],
    ))
    mock_llm.with_structured_output.return_value = mock_structured

    state = {
        "messages": [{"role": "user", "content": "推荐类似盗梦空间的电影"}],
        "query": "推荐类似盗梦空间的电影",
        "entities": [],
        "graph_results": [],
        "rag_results": [],
    }

    result = await entity_extract(state, llm=mock_llm)
    assert result["entities"] == [{"type": "movie", "name": "盗梦空间"}]
