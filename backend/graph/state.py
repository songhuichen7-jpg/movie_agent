# backend/graph/state.py
from typing import Annotated
from typing_extensions import TypedDict
import operator


class MovieAgentState(TypedDict):
    """Movie Agent 的共享状态。

    带 Annotated[list, operator.add] 的字段在多节点/并行节点中累加。
    其余字段每轮覆盖。
    """
    messages: Annotated[list, operator.add]
    intent: str
    query: str
    entities: list
    graph_results: Annotated[list, operator.add]
    rag_results: Annotated[list, operator.add]
    recommendations: list
    context_cache: dict
    prepared_prompt: str
