# backend/main.py
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.config import Settings
from backend.api.chat import router
from backend.services.llm_service import create_llm, create_embeddings
from backend.services.neo4j_service import Neo4jService
from backend.services.chroma_service import ChromaService
from backend.graph.workflow import build_workflow


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        llm = create_llm(settings)
        embeddings = create_embeddings(settings)
        neo4j = Neo4jService(
            uri=settings.neo4j_uri,
            user=settings.neo4j_user,
            password=settings.neo4j_password,
        )
        chroma = ChromaService(
            persist_directory=settings.chroma_persist_dir,
            embeddings=embeddings,
        )

        from langgraph.checkpoint.memory import InMemorySaver
        checkpointer = InMemorySaver()

        graph = build_workflow(
            llm=llm,
            neo4j_service=neo4j,
            chroma_service=chroma,
            checkpointer=checkpointer,
        )

        app.state.graph = graph
        app.state.neo4j = neo4j
        app.state.llm = llm

        yield

        await neo4j.close()

    app = FastAPI(title="Movie Agent", lifespan=lifespan)

    # CORS
    origins = [o.strip() for o in settings.allowed_origins.split(",")]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    # API routes
    app.include_router(router)

    # Serve frontend static files (production)
    dist_dir = Path(__file__).parent.parent / "frontend" / "dist"
    if dist_dir.exists():
        app.mount("/", StaticFiles(directory=dist_dir, html=True), name="frontend")

    return app


app = create_app()
