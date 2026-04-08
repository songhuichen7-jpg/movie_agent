# tests/test_state.py
from backend.graph.state import MovieAgentState


def test_state_has_required_fields():
    state = MovieAgentState(
        messages=[],
        intent="",
        query="",
        entities=[],
        graph_results=[],
        rag_results=[],
        recommendations=[],
        context_cache={},
    )
    assert state["messages"] == []
    assert state["intent"] == ""
    assert state["context_cache"] == {}


def test_state_messages_type_annotation():
    """验证 messages 字段有 reducer 注解。"""
    import typing
    hints = typing.get_type_hints(MovieAgentState, include_extras=True)
    messages_hint = hints["messages"]
    assert hasattr(messages_hint, "__metadata__"), "messages 缺少 Annotated reducer"


def test_state_graph_results_type_annotation():
    """验证 graph_results 字段有 reducer 注解。"""
    import typing
    hints = typing.get_type_hints(MovieAgentState, include_extras=True)
    hint = hints["graph_results"]
    assert hasattr(hint, "__metadata__"), "graph_results 缺少 Annotated reducer"
