# backend/services/tmdb_service.py
import httpx


class TMDBService:
    def __init__(self, api_key: str, base_url: str = "https://api.themoviedb.org/3"):
        self.api_key = api_key
        self.base_url = base_url
        self.client = httpx.AsyncClient(
            base_url=base_url,
            params={"api_key": api_key, "language": "zh-CN"},
            timeout=30.0,
        )

    POSTER_BASE_URL = "https://image.tmdb.org/t/p/w500"

    def parse_movie(self, raw: dict) -> dict:
        poster_path = raw.get("poster_path", "")
        return {
            "tmdb_id": raw["id"],
            "title": raw["title"],
            "overview": raw.get("overview", ""),
            "release_date": raw.get("release_date", ""),
            "rating": raw.get("vote_average", 0.0),
            "genres": [g["name"] for g in raw.get("genres", [])],
            "poster_url": f"{self.POSTER_BASE_URL}{poster_path}" if poster_path else "",
        }

    def parse_credits(self, raw_credits: dict) -> dict:
        actors = [
            {
                "tmdb_id": p["id"],
                "name": p["name"],
                "known_for_department": p.get("known_for_department", "Acting"),
            }
            for p in raw_credits.get("cast", [])[:10]
        ]
        directors = [
            {
                "tmdb_id": p["id"],
                "name": p["name"],
                "known_for_department": p.get("known_for_department", "Directing"),
            }
            for p in raw_credits.get("crew", [])
            if p.get("job") == "Director"
        ]
        return {"actors": actors, "directors": directors}

    async def fetch_popular_movies(self, pages: int = 5) -> list[dict]:
        movies = []
        for page in range(1, pages + 1):
            resp = await self.client.get(f"/movie/popular", params={"page": page})
            resp.raise_for_status()
            movies.extend(resp.json()["results"])
        return movies

    async def fetch_movie_detail(self, tmdb_id: int) -> dict:
        resp = await self.client.get(f"/movie/{tmdb_id}")
        resp.raise_for_status()
        return resp.json()

    async def fetch_movie_credits(self, tmdb_id: int) -> dict:
        resp = await self.client.get(f"/movie/{tmdb_id}/credits")
        resp.raise_for_status()
        return resp.json()

    async def fetch_movie_reviews(self, tmdb_id: int) -> list[str]:
        resp = await self.client.get(
            f"/movie/{tmdb_id}/reviews",
            params={"language": "en-US"},
        )
        resp.raise_for_status()
        return [r["content"] for r in resp.json().get("results", [])]

    async def close(self):
        await self.client.aclose()
