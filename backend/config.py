# backend/config.py
import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # LLM (OpenRouter)
    openrouter_api_key: str
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = "openai/gpt-4o"
    embedding_model: str = "openai/text-embedding-3-small"

    # TMDB
    tmdb_api_key: str

    # Neo4j
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "neo4jpassword"

    # PostgreSQL
    postgres_uri: str = "postgresql://postgres:postgres@localhost:5432/movie_agent"

    # ChromaDB
    chroma_persist_dir: str = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")

    # CORS
    allowed_origins: str = "*"

    # Server
    server_host: str = "0.0.0.0"
    server_port: int = 8000
    server_workers: int = 1

    model_config = {"env_file": ".env", "extra": "ignore"}
