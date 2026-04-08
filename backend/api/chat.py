# backend/api/chat.py
import json
import uuid

from fastapi import APIRouter, Request
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    thread_id: str | None = None


@router.post("/api/chat")
async def chat(request: Request, body: ChatRequest):
    """SSE 流式对话接口。"""
    graph = request.app.state.graph
    thread_id = body.thread_id or str(uuid.uuid4())

    config = {
        "configurable": {"thread_id": thread_id},
        "recursion_limit": 15,
    }

    input_state = {
        "messages": [{"role": "user", "content": body.message}],
        "query": body.message,
        "entities": [],
        "graph_results": [],
        "rag_results": [],
        "recommendations": [],
    }

    async def event_generator():
        try:
            async for chunk in graph.astream(input_state, config, stream_mode="updates"):
                for node_name, update in chunk.items():
                    if node_name == "response_node":
                        yield {
                            "event": "message",
                            "data": json.dumps({
                                "thread_id": thread_id,
                                "reply": update.get("messages", [{}])[-1].get("content", "") if update.get("messages") else "",
                                "recommendations": update.get("recommendations", []),
                                "sources": {
                                    "graph": update.get("graph_results", []),
                                    "rag": update.get("rag_results", []),
                                },
                            }, ensure_ascii=False),
                        }
            yield {"event": "done", "data": "{}"}
        except Exception as e:
            yield {"event": "error", "data": json.dumps({"error": str(e)})}

    return EventSourceResponse(event_generator())


@router.get("/api/health")
async def health():
    return {"status": "ok"}
