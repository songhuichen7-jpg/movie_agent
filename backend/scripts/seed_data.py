"""
数据初始化脚本：从 TMDB 拉取电影数据，写入 Neo4j 图谱和 ChromaDB 向量库。
运行方式: uv run python -m backend.scripts.seed_data
"""
import asyncio

from backend.config import Settings
from backend.services.tmdb_service import TMDBService
from backend.services.neo4j_service import Neo4jService
from backend.services.chroma_service import ChromaService
from backend.services.llm_service import create_embeddings


async def neo4j_run_safe(neo4j: Neo4jService, cypher: str, params: dict, retries: int = 3):
    """带重试的 Neo4j 查询，连接断开时自动重连。"""
    for attempt in range(retries):
        try:
            await neo4j.run_query(cypher, params)
            return
        except Exception as e:
            if attempt < retries - 1:
                print(f"  Neo4j 错误，重试 ({attempt+1}/{retries}): {e}")
                await asyncio.sleep(2)
            else:
                print(f"  Neo4j 写入失败，跳过: {e}")


async def seed(pages: int = 5, skip: int = 0):
    settings = Settings()
    tmdb = TMDBService(api_key=settings.tmdb_api_key)
    neo4j = Neo4jService(uri=settings.neo4j_uri, user=settings.neo4j_user, password=settings.neo4j_password)
    embeddings = create_embeddings(settings)
    chroma = ChromaService(persist_directory="./chroma_db", embeddings=embeddings)

    print(f"正在从 TMDB 拉取 {pages} 页热门电影...")
    raw_movies = await tmdb.fetch_popular_movies(pages=pages)
    print(f"拉取到 {len(raw_movies)} 部电影，跳过前 {skip} 部")

    all_movies = []
    for i, raw in enumerate(raw_movies):
        if i < skip:
            continue

        tmdb_id = raw["id"]
        print(f"[{i+1}/{len(raw_movies)}] 处理: {raw.get('title', 'Unknown')}")

        try:
            detail = await tmdb.fetch_movie_detail(tmdb_id)
            credits = await tmdb.fetch_movie_credits(tmdb_id)
            reviews = await tmdb.fetch_movie_reviews(tmdb_id)
        except Exception as e:
            print(f"  TMDB 请求失败，跳过: {e}")
            await asyncio.sleep(0.5)
            continue

        movie = tmdb.parse_movie(detail)
        parsed_credits = tmdb.parse_credits(credits)
        all_movies.append(movie)

        # 写入 Neo4j
        cypher, params = Neo4jService.build_merge_movie_cypher(movie)
        await neo4j_run_safe(neo4j, cypher, params)

        for director in parsed_credits["directors"]:
            c, p = Neo4jService.build_merge_person_cypher(director)
            await neo4j_run_safe(neo4j, c, p)
            c, p = Neo4jService.build_directed_by_cypher(tmdb_id, director["tmdb_id"])
            await neo4j_run_safe(neo4j, c, p)

        for actor in parsed_credits["actors"]:
            c, p = Neo4jService.build_merge_person_cypher(actor)
            await neo4j_run_safe(neo4j, c, p)
            c, p = Neo4jService.build_acted_by_cypher(tmdb_id, actor["tmdb_id"])
            await neo4j_run_safe(neo4j, c, p)

        for genre in movie["genres"]:
            c, p = Neo4jService.build_has_genre_cypher(tmdb_id, genre)
            await neo4j_run_safe(neo4j, c, p)

        if reviews:
            chroma.add_movie_reviews(tmdb_id, movie["title"], reviews)

        # TMDB 限流
        await asyncio.sleep(0.3)

        # 每 50 部打印进度
        if (i + 1) % 50 == 0:
            print(f"--- 已处理 {i+1}/{len(raw_movies)} ---")

    print("正在写入 ChromaDB overview 向量...")
    chroma.add_movie_overviews(all_movies)

    print(f"完成！本次新增 {len(all_movies)} 部电影")
    await tmdb.close()
    await neo4j.close()


if __name__ == "__main__":
    import sys
    pages = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    skip = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    asyncio.run(seed(pages=pages, skip=skip))
