# backend/config.py
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # LLM (OpenRouter)
    openrouter_api_key: str
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = "openai/gpt-4o"

    # Embedding (OpenAI 直连)
    openai_api_key: str

    # TMDB
    tmdb_api_key: str

    # Neo4j
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "neo4jpassword"

    # PostgreSQL
    postgres_uri: str = "postgresql://postgres:postgres@localhost:5432/movie_agent"

    model_config = {"env_file": ".env", "extra": "ignore"}
