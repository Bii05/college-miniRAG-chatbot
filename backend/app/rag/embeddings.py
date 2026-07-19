"""Local embedding model (sentence-transformers), used for both indexing
chunks into Chroma at build time and embedding the user's query at
retrieval time. Using the same embedding function for both is what makes
the cosine similarity scores between them meaningful.
"""

from functools import lru_cache

from chromadb import Documents, EmbeddingFunction, Embeddings
from sentence_transformers import SentenceTransformer

from app.core.config import EMBEDDING_MODEL_NAME


@lru_cache(maxsize=1)
def _load_model() -> SentenceTransformer:
    return SentenceTransformer(EMBEDDING_MODEL_NAME)


class LocalEmbeddingFunction(EmbeddingFunction):
    """Chroma-compatible embedding function backed by sentence-transformers."""

    def __call__(self, input: Documents) -> Embeddings:
        model = _load_model()
        vectors = model.encode(list(input), normalize_embeddings=True)
        return vectors.tolist()
