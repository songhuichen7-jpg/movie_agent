# backend/services/llm_service.py
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from backend.config import Settings


def create_llm(settings: Settings) -> ChatOpenAI:
    """创建 LLM 实例，通过 OpenRouter 调用 GPT-4o。"""
    return ChatOpenAI(
        model=settings.openrouter_model,
        api_key=settings.openrouter_api_key,
        base_url=settings.openrouter_base_url,
        temperature=0,
    )


def create_embeddings(settings: Settings) -> OpenAIEmbeddings:
    """创建 Embedding 实例，直接调 OpenAI API。"""
    return OpenAIEmbeddings(
        model="text-embedding-3-small",
        api_key=settings.openai_api_key,
    )
