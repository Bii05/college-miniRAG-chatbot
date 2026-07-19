"""Thin wrapper around a persistent local Chroma collection."""

import chromadb

from app.core import config
from app.ingestion.chunk import Chunk
from app.rag.embeddings import LocalEmbeddingFunction

_client: chromadb.ClientAPI | None = None


def get_client() -> chromadb.ClientAPI:
    global _client
    if _client is None:
        config.VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(path=str(config.VECTORSTORE_DIR))
    return _client


def get_collection():
    return get_client().get_or_create_collection(
        name=config.CHROMA_COLLECTION_NAME,
        embedding_function=LocalEmbeddingFunction(),
        metadata={"hnsw:space": "cosine"},
    )


def reset_collection():
    """Drop and recreate the collection — used by build_index.py for a clean rebuild."""
    client = get_client()
    existing = {c.name for c in client.list_collections()}
    if config.CHROMA_COLLECTION_NAME in existing:
        client.delete_collection(config.CHROMA_COLLECTION_NAME)
    return get_collection()


def add_chunks(chunks: list[Chunk]) -> None:
    if not chunks:
        return
    collection = get_collection()
    batch_size = 500
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        collection.add(
            ids=[c.chunk_id for c in batch],
            documents=[c.embed_text for c in batch],
            metadatas=[
                {
                    "url": c.url,
                    "title": c.title,
                    "heading_path": " > ".join(c.heading_path),
                    "text": c.text,
                }
                for c in batch
            ],
        )
