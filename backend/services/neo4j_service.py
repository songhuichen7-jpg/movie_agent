# backend/services/neo4j_service.py
from neo4j import AsyncGraphDatabase, AsyncDriver


class Neo4jService:
    def __init__(self, uri: str, user: str, password: str):
        self.driver: AsyncDriver = AsyncGraphDatabase.driver(uri, auth=(user, password))

    async def close(self):
        await self.driver.close()

    async def run_query(self, cypher: str, params: dict | None = None) -> list[dict]:
        async with self.driver.session() as session:
            result = await session.run(cypher, params or {})
            return [record.data() async for record in result]

    @staticmethod
    def build_merge_movie_cypher(movie: dict) -> tuple[str, dict]:
        cypher = """
        MERGE (m:Movie {tmdb_id: $tmdb_id})
        SET m.title = $title, m.overview = $overview,
            m.release_date = $release_date, m.rating = $rating,
            m.poster_url = $poster_url
        """
        params = {
            "tmdb_id": movie["tmdb_id"],
            "title": movie["title"],
            "overview": movie.get("overview", ""),
            "release_date": movie.get("release_date", ""),
            "rating": movie.get("rating", 0.0),
            "poster_url": movie.get("poster_url", ""),
        }
        return cypher, params

    @staticmethod
    def build_merge_person_cypher(person: dict) -> tuple[str, dict]:
        cypher = """
        MERGE (p:Person {tmdb_id: $tmdb_id})
        SET p.name = $name, p.known_for_department = $department
        """
        return cypher, {
            "tmdb_id": person["tmdb_id"],
            "name": person["name"],
            "department": person.get("known_for_department", ""),
        }

    @staticmethod
    def build_directed_by_cypher(movie_tmdb_id: int, person_tmdb_id: int) -> tuple[str, dict]:
        cypher = """
        MATCH (m:Movie {tmdb_id: $movie_id}), (p:Person {tmdb_id: $person_id})
        MERGE (m)-[:DIRECTED_BY]->(p)
        """
        return cypher, {"movie_id": movie_tmdb_id, "person_id": person_tmdb_id}

    @staticmethod
    def build_acted_by_cypher(movie_tmdb_id: int, person_tmdb_id: int) -> tuple[str, dict]:
        cypher = """
        MATCH (m:Movie {tmdb_id: $movie_id}), (p:Person {tmdb_id: $person_id})
        MERGE (m)-[:ACTED_BY]->(p)
        MERGE (p)-[:ACTED_IN]->(m)
        """
        return cypher, {"movie_id": movie_tmdb_id, "person_id": person_tmdb_id}

    @staticmethod
    def build_has_genre_cypher(movie_tmdb_id: int, genre_name: str) -> tuple[str, dict]:
        cypher = """
        MATCH (m:Movie {tmdb_id: $movie_id})
        MERGE (g:Genre {name: $genre_name})
        MERGE (m)-[:HAS_GENRE]->(g)
        """
        return cypher, {"movie_id": movie_tmdb_id, "genre_name": genre_name}

    @staticmethod
    def build_find_similar_cypher(tmdb_ids: list[int], strategy: str = "director") -> tuple[str, dict]:
        if strategy == "director":
            cypher = """
            MATCH (m:Movie)-[:DIRECTED_BY]->(d:Person)<-[:DIRECTED_BY]-(other:Movie)
            WHERE m.tmdb_id IN $input_ids AND NOT other.tmdb_id IN $input_ids
            RETURN DISTINCT other.tmdb_id AS tmdb_id, other.title AS title,
                   other.rating AS rating, other.poster_url AS poster_url, d.name AS shared_director
            ORDER BY other.rating DESC LIMIT 20
            """
        elif strategy == "genre":
            cypher = """
            MATCH (m:Movie)-[:HAS_GENRE]->(g:Genre)<-[:HAS_GENRE]-(other:Movie)
            WHERE m.tmdb_id IN $input_ids AND NOT other.tmdb_id IN $input_ids
            WITH other, COUNT(DISTINCT g) AS shared_genres
            RETURN other.tmdb_id AS tmdb_id, other.title AS title,
                   other.rating AS rating, other.poster_url AS poster_url, shared_genres
            ORDER BY shared_genres DESC, other.rating DESC LIMIT 20
            """
        else:
            cypher = """
            MATCH (m:Movie)-[:DIRECTED_BY]->(d:Person)<-[:DIRECTED_BY]-(other:Movie)
            WHERE m.tmdb_id IN $input_ids AND NOT other.tmdb_id IN $input_ids
            RETURN DISTINCT other.tmdb_id AS tmdb_id, other.title AS title, other.rating AS rating, other.poster_url AS poster_url
            ORDER BY other.rating DESC LIMIT 20
            """
        return cypher, {"input_ids": tmdb_ids}

    @staticmethod
    def build_relationship_query_cypher(person_name_a: str, person_name_b: str) -> tuple[str, dict]:
        cypher = """
        MATCH (a:Person {name: $name_a})-[:DIRECTED_BY|ACTED_BY*1..2]-(m:Movie)-[:DIRECTED_BY|ACTED_BY*1..2]-(b:Person {name: $name_b})
        RETURN DISTINCT m.title AS movie, m.tmdb_id AS tmdb_id
        LIMIT 20
        """
        return cypher, {"name_a": person_name_a, "name_b": person_name_b}

    @staticmethod
    def build_explore_genre_cypher(genre_name: str) -> tuple[str, dict]:
        cypher = """
        MATCH (g:Genre {name: $genre_name})<-[:HAS_GENRE]-(m:Movie)
        RETURN m.tmdb_id AS tmdb_id, m.title AS title, m.rating AS rating, m.poster_url AS poster_url
        ORDER BY m.rating DESC LIMIT 20
        """
        return cypher, {"genre_name": genre_name}
