# tests/test_neo4j_service.py
import pytest
from backend.services.neo4j_service import Neo4jService


def test_build_create_movie_cypher():
    movie = {
        "tmdb_id": 550,
        "title": "Fight Club",
        "overview": "An insomniac...",
        "release_date": "1999-10-15",
        "rating": 8.4,
    }
    cypher, params = Neo4jService.build_merge_movie_cypher(movie)
    assert "MERGE" in cypher
    assert params["tmdb_id"] == 550
    assert params["title"] == "Fight Club"


def test_build_relationship_cypher():
    cypher, params = Neo4jService.build_directed_by_cypher(
        movie_tmdb_id=550, person_tmdb_id=7467
    )
    assert "DIRECTED_BY" in cypher
    assert params["movie_id"] == 550
    assert params["person_id"] == 7467


def test_build_find_similar_by_director_cypher():
    cypher, params = Neo4jService.build_find_similar_cypher(
        tmdb_ids=[550, 680], strategy="director"
    )
    assert "DIRECTED_BY" in cypher
    assert params["input_ids"] == [550, 680]
