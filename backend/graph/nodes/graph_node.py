# backend/graph/nodes/graph_node.py
from backend.services.neo4j_service import Neo4jService


async def graph_node(state: dict, neo4j_service: Neo4jService | None = None) -> dict:
    intent = state["intent"]
    entities = state.get("entities", [])

    if intent == "recommend":
        return await _handle_recommend(entities, neo4j_service)
    elif intent == "relationship":
        return await _handle_relationship(entities, neo4j_service)
    elif intent == "compare":
        return await _handle_recommend(entities, neo4j_service)
    elif intent == "explore":
        return await _handle_explore(entities, neo4j_service)
    else:
        return {"graph_results": []}


async def _handle_recommend(entities: list[dict], neo4j: Neo4jService) -> dict:
    movie_names = [e["name"] for e in entities if e["type"] == "movie"]
    if not movie_names:
        return {"graph_results": []}

    tmdb_ids = []
    for name in movie_names:
        results = await neo4j.run_query(
            "MATCH (m:Movie) WHERE m.title CONTAINS $name RETURN m.tmdb_id AS tmdb_id LIMIT 1",
            {"name": name},
        )
        if results:
            tmdb_ids.append(results[0]["tmdb_id"])

    if not tmdb_ids:
        return {"graph_results": []}

    cypher, params = Neo4jService.build_find_similar_cypher(tmdb_ids, strategy="director")
    director_results = await neo4j.run_query(cypher, params)

    cypher, params = Neo4jService.build_find_similar_cypher(tmdb_ids, strategy="genre")
    genre_results = await neo4j.run_query(cypher, params)

    seen = set()
    combined = []
    for r in director_results + genre_results:
        if r["tmdb_id"] not in seen:
            seen.add(r["tmdb_id"])
            combined.append(r)

    return {"graph_results": combined}


async def _handle_relationship(entities: list[dict], neo4j: Neo4jService) -> dict:
    persons = [e["name"] for e in entities if e["type"] == "person"]
    if len(persons) >= 2:
        cypher, params = Neo4jService.build_relationship_query_cypher(persons[0], persons[1])
        results = await neo4j.run_query(cypher, params)
        return {"graph_results": results}
    return {"graph_results": []}


async def _handle_explore(entities: list[dict], neo4j: Neo4jService) -> dict:
    genres = [e["name"] for e in entities if e["type"] == "genre"]
    if genres:
        cypher, params = Neo4jService.build_explore_genre_cypher(genres[0])
        results = await neo4j.run_query(cypher, params)
        return {"graph_results": results}
    return {"graph_results": []}
