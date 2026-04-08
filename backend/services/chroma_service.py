# backend/services/chroma_service.py
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


class ChromaService:
    def __init__(self, persist_directory: str, embeddings: OpenAIEmbeddings):
        self.embeddings = embeddings
        self.persist_directory = persist_directory
        self.overview_store = Chroma(
            collection_name="movie_overviews",
            persist_directory=persist_directory,
            embedding_function=embeddings,
        )
        self.review_store = Chroma(
            collection_name="movie_reviews",
            persist_directory=persist_directory,
            embedding_function=embeddings,
        )
        self.review_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=200
        )

    @property
    def overview_collection(self):
        return self.overview_store._collection

    def add_movie_overviews(self, movies: list[dict]) -> None:
        docs = [
            Document(
                page_content=m["overview"],
                metadata={"tmdb_id": m["tmdb_id"], "title": m["title"]},
            )
            for m in movies
            if m.get("overview")
        ]
        if docs:
            self.overview_store.add_documents(docs)

    def add_movie_reviews(self, tmdb_id: int, title: str, reviews: list[str]) -> None:
        docs = [
            Document(
                page_content=r,
                metadata={"tmdb_id": tmdb_id, "title": title},
            )
            for r in reviews
        ]
        splits = self.review_splitter.split_documents(docs)
        if splits:
            self.review_store.add_documents(splits)

    def search_similar(
        self, query: str, k: int = 5, filter_tmdb_ids: list[int] | None = None
    ) -> list[Document]:
        search_kwargs: dict = {"k": k}
        if filter_tmdb_ids:
            search_kwargs["filter"] = {"tmdb_id": {"$in": filter_tmdb_ids}}
        return self.overview_store.similarity_search(query, **search_kwargs)

    def search_reviews(
        self, query: str, k: int = 5, filter_tmdb_ids: list[int] | None = None
    ) -> list[Document]:
        search_kwargs: dict = {"k": k}
        if filter_tmdb_ids:
            search_kwargs["filter"] = {"tmdb_id": {"$in": filter_tmdb_ids}}
        return self.review_store.similarity_search(query, **search_kwargs)
