# backend/graph/nodes/entity_extract.py
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI


class ExtractedEntities(BaseModel):
    """从用户输入中提取的实体。"""
    movies: list[str] = Field(default_factory=list, description="电影名称列表")
    persons: list[str] = Field(default_factory=list, description="人物名称列表")
    genres: list[str] = Field(default_factory=list, description="电影类型列表")


EXTRACT_PROMPT = """从用户的输入中提取以下实体：
- movies: 提到的电影名称
- persons: 提到的导演、演员等人物名称
- genres: 提到的电影类型（如科幻、动作、剧情等）

用户输入: {query}"""


async def entity_extract(state: dict, llm: ChatOpenAI | None = None) -> dict:
    query = state["query"]
    structured_llm = llm.with_structured_output(ExtractedEntities)
    result = await structured_llm.ainvoke(EXTRACT_PROMPT.format(query=query))

    entities = []
    for name in result.movies:
        entities.append({"type": "movie", "name": name})
    for name in result.persons:
        entities.append({"type": "person", "name": name})
    for name in result.genres:
        entities.append({"type": "genre", "name": name})

    return {"entities": entities}
