# backend/graph/workflow.py
from functools import partial

from langgraph.graph import StateGraph, START, END
from langgraph.types import RetryPolicy

from backend.graph.state import MovieAgentState
from backend.graph.nodes.entity_extract import entity_extract
from backend.graph.nodes.intent_router import intent_router
from backend.graph.nodes.graph_node import graph_node
from backend.graph.nodes.rag_node import rag_node
from backend.graph.nodes.followup_node import followup_node
from backend.graph.nodes.response_node import response_node


def build_workflow(llm, neo4j_service, chroma_service, checkpointer=None):
    """构建并编译 LangGraph workflow。"""
    retry = RetryPolicy(max_attempts=3)

    builder = StateGraph(MovieAgentState)

    # 注册节点，用 partial 注入依赖
    builder.add_node("entity_extract", partial(entity_extract, llm=llm))
    builder.add_node("intent_router", partial(intent_router, llm=llm))
    builder.add_node("graph_node", partial(graph_node, neo4j_service=neo4j_service), retry_policy=retry)
    builder.add_node("rag_node", partial(rag_node, chroma_service=chroma_service), retry_policy=retry)
    builder.add_node("followup_node", partial(followup_node, chroma_service=chroma_service))
    builder.add_node("response_node", partial(response_node, llm=llm, neo4j_service=neo4j_service))

    # 边定义
    builder.add_edge(START, "entity_extract")
    builder.add_edge("entity_extract", "intent_router")
    # intent_router uses Command to route dynamically to: graph_node, followup_node, or response_node
    builder.add_edge("graph_node", "rag_node")
    builder.add_edge("rag_node", "response_node")
    builder.add_edge("followup_node", "response_node")
    builder.add_edge("response_node", END)

    return builder.compile(checkpointer=checkpointer)
