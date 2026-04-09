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
        return await _handle_compare(entities, neo4j_service)
    elif intent == "explore":
        return await _handle_explore(entities, neo4j_service)
    else:
        return {"graph_results": []}


# --- recommend: 找类似电影 / 按类型 / 按人物 ---

async def _handle_recommend(entities: list[dict], neo4j: Neo4jService) -> dict:
    movie_names = [e["name"] for e in entities if e["type"] == "movie"]
    genre_names = [e["name"] for e in entities if e["type"] == "genre"]
    person_names = [e["name"] for e in entities if e["type"] == "person"]

    # 有电影名：找类似电影（同导演 + 同类型）
    if movie_names:
        tmdb_ids = await _resolve_movie_ids(movie_names, neo4j)

        if not tmdb_ids:
            if genre_names or person_names:
                return await _handle_explore(entities, neo4j)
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

    # 没有电影名：按类型或人物推荐
    if genre_names or person_names:
        return await _handle_explore(entities, neo4j)

    return {"graph_results": []}


# --- compare: 对比两部电影或两个人物 ---

async def _handle_compare(entities: list[dict], neo4j: Neo4jService) -> dict:
    movie_names = [e["name"] for e in entities if e["type"] == "movie"]
    person_names = [e["name"] for e in entities if e["type"] == "person"]

    results = []

    # 对比电影：返回两部电影各自的详情
    if len(movie_names) >= 2:
        for name in movie_names[:2]:
            rows = await neo4j.run_query(
                """
                MATCH (m:Movie) WHERE m.title CONTAINS $name
                OPTIONAL MATCH (m)-[:DIRECTED_BY]->(d:Person)
                OPTIONAL MATCH (m)-[:HAS_GENRE]->(g:Genre)
                WITH m, collect(DISTINCT d.name) AS directors, collect(DISTINCT g.name) AS genres
                RETURN m.tmdb_id AS tmdb_id, m.title AS title, m.rating AS rating,
                       m.poster_url AS poster_url, directors, genres
                LIMIT 1
                """,
                {"name": name},
            )
            results.extend(rows)

    # 对比导演：返回各自的电影作品
    elif len(person_names) >= 2:
        for name in person_names[:2]:
            rows = await neo4j.run_query(
                """
                MATCH (m:Movie)-[:DIRECTED_BY]->(p:Person)
                WHERE p.name CONTAINS $name
                RETURN m.tmdb_id AS tmdb_id, m.title AS title, m.rating AS rating,
                       m.poster_url AS poster_url, p.name AS shared_director
                ORDER BY m.rating DESC LIMIT 10
                """,
                {"name": name},
            )
            results.extend(rows)

    # fallback: 混合实体按 recommend 处理
    elif movie_names or person_names:
        return await _handle_recommend(entities, neo4j)

    return {"graph_results": results}


# --- relationship: 查询关系 ---

async def _handle_relationship(entities: list[dict], neo4j: Neo4jService) -> dict:
    persons = [e["name"] for e in entities if e["type"] == "person"]
    movies = [e["name"] for e in entities if e["type"] == "movie"]

    # 两个人物之间的关系
    if len(persons) >= 2:
        cypher, params = Neo4jService.build_relationship_query_cypher(persons[0], persons[1])
        results = await neo4j.run_query(cypher, params)
        return {"graph_results": results}

    # 两部电影之间的关系（共同导演/演员/类型）
    if len(movies) >= 2:
        ids = await _resolve_movie_ids(movies[:2], neo4j)
        if len(ids) >= 2:
            results = await neo4j.run_query(
                """
                MATCH (m1:Movie {tmdb_id: $id1}), (m2:Movie {tmdb_id: $id2})
                OPTIONAL MATCH (m1)-[:DIRECTED_BY]->(d:Person)<-[:DIRECTED_BY]-(m2)
                OPTIONAL MATCH (m1)-[:ACTED_BY]->(a:Person)<-[:ACTED_BY]-(m2)
                OPTIONAL MATCH (m1)-[:HAS_GENRE]->(g:Genre)<-[:HAS_GENRE]-(m2)
                RETURN m1.title AS movie1, m2.title AS movie2,
                       collect(DISTINCT d.name) AS shared_directors,
                       collect(DISTINCT a.name) AS shared_actors,
                       collect(DISTINCT g.name) AS shared_genres
                """,
                {"id1": ids[0], "id2": ids[1]},
            )
            return {"graph_results": results}

    # 一个人物 + 一部电影
    if persons and movies:
        movie_ids = await _resolve_movie_ids(movies[:1], neo4j)
        if movie_ids:
            results = await neo4j.run_query(
                """
                MATCH (m:Movie {tmdb_id: $mid})
                OPTIONAL MATCH (m)-[:DIRECTED_BY]->(d:Person) WHERE d.name CONTAINS $pname
                OPTIONAL MATCH (m)-[:ACTED_BY]->(a:Person) WHERE a.name CONTAINS $pname
                RETURN m.title AS title, d.name AS as_director, a.name AS as_actor
                """,
                {"mid": movie_ids[0], "pname": persons[0]},
            )
            return {"graph_results": results}

    # 单个人物：查合作关系
    if len(persons) == 1:
        return await _handle_explore(entities, neo4j)

    return {"graph_results": []}


# --- explore: 探索类型/人物/电影 ---

async def _handle_explore(entities: list[dict], neo4j: Neo4jService) -> dict:
    genres = [e["name"] for e in entities if e["type"] == "genre"]
    persons = [e["name"] for e in entities if e["type"] == "person"]
    movies = [e["name"] for e in entities if e["type"] == "movie"]

    results = []
    seen = set()

    # 按类型
    if genres:
        cypher, params = Neo4jService.build_explore_genre_cypher(genres[0])
        for r in await neo4j.run_query(cypher, params):
            if r["tmdb_id"] not in seen:
                seen.add(r["tmdb_id"])
                results.append(r)

    # 按人物（同时查导演和出演）
    if persons:
        for name in persons:
            directed = await neo4j.run_query(
                """
                MATCH (m:Movie)-[:DIRECTED_BY]->(p:Person)
                WHERE p.name CONTAINS $name
                RETURN m.tmdb_id AS tmdb_id, m.title AS title, m.rating AS rating,
                       m.poster_url AS poster_url, p.name AS shared_director
                ORDER BY m.rating DESC LIMIT 20
                """,
                {"name": name},
            )
            for r in directed:
                if r["tmdb_id"] not in seen:
                    seen.add(r["tmdb_id"])
                    results.append(r)

            acted = await neo4j.run_query(
                """
                MATCH (m:Movie)-[:ACTED_BY]->(p:Person)
                WHERE p.name CONTAINS $name
                RETURN m.tmdb_id AS tmdb_id, m.title AS title, m.rating AS rating,
                       m.poster_url AS poster_url
                ORDER BY m.rating DESC LIMIT 20
                """,
                {"name": name},
            )
            for r in acted:
                if r["tmdb_id"] not in seen:
                    seen.add(r["tmdb_id"])
                    results.append(r)

    # 按电影名（了解某部电影）
    if movies:
        for name in movies:
            rows = await neo4j.run_query(
                """
                MATCH (m:Movie) WHERE m.title CONTAINS $name
                RETURN m.tmdb_id AS tmdb_id, m.title AS title, m.rating AS rating, m.poster_url AS poster_url
                LIMIT 5
                """,
                {"name": name},
            )
            for r in rows:
                if r["tmdb_id"] not in seen:
                    seen.add(r["tmdb_id"])
                    results.append(r)

    return {"graph_results": results}


# --- 工具函数 ---

async def _resolve_movie_ids(names: list[str], neo4j: Neo4jService) -> list[int]:
    """根据电影名模糊匹配 tmdb_id。"""
    ids = []
    for name in names:
        results = await neo4j.run_query(
            "MATCH (m:Movie) WHERE m.title CONTAINS $name RETURN m.tmdb_id AS tmdb_id LIMIT 1",
            {"name": name},
        )
        if results:
            ids.append(results[0]["tmdb_id"])
    return ids
