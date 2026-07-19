"""Retrieves the most relevant chunks for a query from Chroma."""

from dataclasses import dataclass

from app.core import config
from app.rag.vectorstore import get_collection


@dataclass
class RetrievedChunk:
    text: str
    url: str
    title: str
    heading_path: str
    score: float  # cosine similarity, higher = more relevant (roughly 0-1)


def retrieve(query: str, top_k: int | None = None) -> list[RetrievedChunk]:
    top_k = top_k or config.RETRIEVAL_TOP_K
    collection = get_collection()
    if collection.count() == 0:
        return []

    results = collection.query(query_texts=[query], n_results=top_k)

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    chunks = []
    for doc, meta, distance in zip(documents, metadatas, distances):
        # collection uses cosine space, so distance = 1 - cosine_similarity
        similarity = 1 - distance
        chunks.append(
            RetrievedChunk(
                text=meta.get("text", doc),
                url=meta["url"],
                title=meta["title"],
                heading_path=meta.get("heading_path", ""),
                score=similarity,
            )
        )
    return chunks
