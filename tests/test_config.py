# tests/test_config.py
import os
import pytest


def test_config_loads_from_env(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
    monkeypatch.setenv("OPENROUTER_MODEL", "openai/gpt-4o")
    monkeypatch.setenv("OPENAI_API_KEY", "test-openai-key")
    monkeypatch.setenv("TMDB_API_KEY", "test-tmdb-key")
    monkeypatch.setenv("NEO4J_URI", "bolt://localhost:7687")
    monkeypatch.setenv("NEO4J_USER", "neo4j")
    monkeypatch.setenv("NEO4J_PASSWORD", "test")
    monkeypatch.setenv("POSTGRES_URI", "postgresql://postgres:postgres@localhost:5432/movie_agent")

    from backend.config import Settings
    settings = Settings()

    assert settings.openrouter_api_key == "test-key"
    assert settings.openai_api_key == "test-openai-key"
    assert settings.tmdb_api_key == "test-tmdb-key"
    assert settings.neo4j_uri == "bolt://localhost:7687"
    assert settings.postgres_uri == "postgresql://postgres:postgres@localhost:5432/movie_agent"
