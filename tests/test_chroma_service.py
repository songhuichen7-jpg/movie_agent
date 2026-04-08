# tests/test_chroma_service.py
import pytest
from backend.services.chroma_service import ChromaService
from langchain_core.documents import Document
from unittest.mock import MagicMock
from langchain_openai import OpenAIEmbeddings


@pytest.fixture
def chroma_service(tmp_path):
    mock_embeddings = MagicMock(spec=OpenAIEmbeddings)
    mock_embeddings.embed_documents.return_value = [[0.1] * 1536, [0.2] * 1536]
    mock_embeddings.embed_query.return_value = [0.1] * 1536

    service = ChromaService(
        persist_directory=str(tmp_path / "chroma"),
        embeddings=mock_embeddings,
    )
    return service


def test_add_movie_overviews(chroma_service):
    movies = [
        {"tmdb_id": 550, "title": "Fight Club", "overview": "An insomniac office worker..."},
        {"tmdb_id": 680, "title": "Pulp Fiction", "overview": "The lives of two mob hitmen..."},
    ]
    chroma_service.add_movie_overviews(movies)
    assert chroma_service.overview_collection.count() == 2


def test_search_returns_results(chroma_service):
    movies = [
        {"tmdb_id": 550, "title": "Fight Club", "overview": "An insomniac office worker..."},
        {"tmdb_id": 680, "title": "Pulp Fiction", "overview": "The lives of two mob hitmen..."},
    ]
    chroma_service.add_movie_overviews(movies)
    results = chroma_service.search_similar("dark psychological thriller", k=2)
    assert len(results) <= 2
    assert all("tmdb_id" in r.metadata for r in results)
