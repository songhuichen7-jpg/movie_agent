# tests/test_tmdb_service.py
import pytest
from backend.services.tmdb_service import TMDBService


@pytest.fixture
def tmdb_service():
    return TMDBService(api_key="fake-key", base_url="https://api.themoviedb.org/3")


def test_parse_movie_detail(tmdb_service):
    raw = {
        "id": 550,
        "title": "Fight Club",
        "overview": "An insomniac office worker...",
        "release_date": "1999-10-15",
        "vote_average": 8.4,
        "genres": [{"id": 18, "name": "Drama"}],
        "poster_path": "/pB8BM7pdSp6B6Ih7QI4S2t0POsFJ.jpg",
    }
    movie = tmdb_service.parse_movie(raw)
    assert movie["tmdb_id"] == 550
    assert movie["title"] == "Fight Club"
    assert movie["rating"] == 8.4
    assert movie["genres"] == ["Drama"]
    assert movie["poster_url"] == "https://image.tmdb.org/t/p/w500/pB8BM7pdSp6B6Ih7QI4S2t0POsFJ.jpg"


def test_parse_credits(tmdb_service):
    raw_credits = {
        "cast": [
            {"id": 819, "name": "Edward Norton", "known_for_department": "Acting", "order": 0},
            {"id": 287, "name": "Brad Pitt", "known_for_department": "Acting", "order": 1},
        ],
        "crew": [
            {"id": 7467, "name": "David Fincher", "job": "Director", "known_for_department": "Directing"},
            {"id": 999, "name": "Someone", "job": "Producer", "known_for_department": "Production"},
        ],
    }
    result = tmdb_service.parse_credits(raw_credits)
    assert len(result["actors"]) == 2
    assert result["actors"][0]["name"] == "Edward Norton"
    assert len(result["directors"]) == 1
    assert result["directors"][0]["name"] == "David Fincher"
