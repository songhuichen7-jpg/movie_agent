# tests/test_workflow.py
import pytest
from unittest.mock import MagicMock, AsyncMock


def test_workflow_builds_without_error():
    from backend.graph.workflow import build_workflow

    mock_llm = MagicMock()
    mock_neo4j = AsyncMock()
    mock_chroma = MagicMock()

    graph = build_workflow(
        llm=mock_llm,
        neo4j_service=mock_neo4j,
        chroma_service=mock_chroma,
        checkpointer=None,
    )
    assert graph is not None


def test_workflow_has_expected_nodes():
    from backend.graph.workflow import build_workflow

    mock_llm = MagicMock()
    mock_neo4j = AsyncMock()
    mock_chroma = MagicMock()

    graph = build_workflow(
        llm=mock_llm,
        neo4j_service=mock_neo4j,
        chroma_service=mock_chroma,
        checkpointer=None,
    )
    node_names = set(graph.nodes.keys())
    assert "entity_extract" in node_names
    assert "intent_router" in node_names
    assert "graph_node" in node_names
    assert "rag_node" in node_names
    assert "followup_node" in node_names
    assert "response_node" in node_names
