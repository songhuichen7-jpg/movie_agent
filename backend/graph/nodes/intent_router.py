# backend/graph/nodes/intent_router.py
from typing import Literal

from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langgraph.types import Command


class ClassifiedIntent(BaseModel):
    """用户意图分类结果。"""
    intent: Literal["recommend", "relationship", "compare", "explore", "followup", "chitchat"] = Field(
        description="用户意图类别"
    )


CLASSIFY_PROMPT = """根据用户输入和对话历史，判断用户的意图类别：

- recommend: 推荐电影（"推荐类似XX的电影"、"有没有好看的科幻片"）
- relationship: 人物关系查询（"这两人合作过吗"、"XX的御用演员"）
- compare: 对比分析（"XX和YY哪个好看"、"对比一下这两部"）
- explore: 类型探索（"科幻片入门"、"诺兰的作品推荐观影顺序"）
- followup: 追问上一轮结果（"第一部详细说说"、"有没有更轻松的"）
- chitchat: 闲聊

用户输入: {query}
对话历史: {history}"""


INTENT_TO_NODE = {
    "recommend": "graph_node",
    "relationship": "graph_node",
    "compare": "graph_node",
    "explore": "graph_node",
    "followup": "followup_node",
    "chitchat": "response_node",
}


async def intent_router(
    state: dict, llm: ChatOpenAI | None = None
) -> Command[Literal["graph_node", "followup_node", "response_node"]]:
    query = state["query"]
    context_cache = state.get("context_cache", {})
    history = state.get("messages", [])[-5:]

    structured_llm = llm.with_structured_output(ClassifiedIntent)
    result = await structured_llm.ainvoke(
        CLASSIFY_PROMPT.format(query=query, history=history)
    )

    intent = result.intent

    # followup 需要有上下文缓存才生效，否则降级为 recommend
    if intent == "followup" and not context_cache:
        intent = "recommend"

    goto = INTENT_TO_NODE[intent]
    return Command(update={"intent": intent}, goto=goto)
