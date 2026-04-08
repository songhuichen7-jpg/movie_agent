# tests/test_intent_router.py
import pytest
from unittest.mock import MagicMock, AsyncMock
from langgraph.types import Command
from backend.graph.nodes.intent_router import intent_router, ClassifiedIntent


@pytest.mark.asyncio
async def test_route_recommend():
    mock_llm = MagicMock()
    mock_structured = MagicMock()
    mock_structured.ainvoke = AsyncMock(return_value=ClassifiedIntent(intent="recommend"))
    mock_llm.with_structured_output.return_value = mock_structured

    state = {
        "messages": [{"role": "user", "content": "推荐类似盗梦空间的电影"}],
        "query": "推荐类似盗梦空间的电影",
        "context_cache": {},
    }

    result = await intent_router(state, llm=mock_llm)
    assert isinstance(result, Command)
    assert result.goto == "graph_node"
    assert result.update["intent"] == "recommend"


@pytest.mark.asyncio
async def test_route_followup_with_cache():
    mock_llm = MagicMock()
    mock_structured = MagicMock()
    mock_structured.ainvoke = AsyncMock(return_value=ClassifiedIntent(intent="followup"))
    mock_llm.with_structured_output.return_value = mock_structured

    state = {
        "messages": [{"role": "user", "content": "第一部详细说说"}],
        "query": "第一部详细说说",
        "context_cache": {"last_recommendations": [{"title": "星际穿越"}]},
    }

    result = await intent_router(state, llm=mock_llm)
    assert isinstance(result, Command)
    assert result.goto == "followup_node"


@pytest.mark.asyncio
async def test_route_relationship():
    mock_llm = MagicMock()
    mock_structured = MagicMock()
    mock_structured.ainvoke = AsyncMock(return_value=ClassifiedIntent(intent="relationship"))
    mock_llm.with_structured_output.return_value = mock_structured

    state = {
        "messages": [{"role": "user", "content": "诺兰和小李子合作过吗"}],
        "query": "诺兰和小李子合作过吗",
        "context_cache": {},
    }

    result = await intent_router(state, llm=mock_llm)
    assert isinstance(result, Command)
    assert result.goto == "graph_node"
    assert result.update["intent"] == "relationship"
