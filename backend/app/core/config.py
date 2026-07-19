"""Central configuration loaded from environment variables (.env)."""

import os
from pathlib import Path

from dotenv import load_dotenv

# backend/app/core/config.py -> backend/ -> project root
BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent

load_dotenv(BACKEND_DIR / ".env")


def _get_int(name: str, default: int) -> int:
    return int(os.getenv(name, str(default)))


def _get_float(name: str, default: float) -> float:
    return float(os.getenv(name, str(default)))


# --- Site / scraping ---
SITE_BASE_URL = os.getenv("SITE_BASE_URL", "https://www.nscet.org/")
CRAWL_MAX_PAGES = _get_int("CRAWL_MAX_PAGES", 60)
CRAWL_DELAY_SECONDS = _get_float("CRAWL_DELAY_SECONDS", 0.5)

# --- Data paths ---
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
CLEANED_DIR = DATA_DIR / "cleaned"
CHUNKS_DIR = DATA_DIR / "chunks"
VECTORSTORE_DIR = DATA_DIR / "vectorstore"

# --- Chunking ---
CHUNK_MAX_CHARS = _get_int("CHUNK_MAX_CHARS", 800)
CHUNK_OVERLAP_CHARS = _get_int("CHUNK_OVERLAP_CHARS", 100)

# --- Embeddings ---
EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME", "all-MiniLM-L6-v2")

# --- Vector DB ---
CHROMA_COLLECTION_NAME = os.getenv("CHROMA_COLLECTION_NAME", "nscet_pages")
RETRIEVAL_TOP_K = _get_int("RETRIEVAL_TOP_K", 4)
# Below this cosine similarity, retrieved chunks are treated as "not relevant
# enough" and the bot falls back to "I don't know" instead of guessing.
RETRIEVAL_MIN_SCORE = _get_float("RETRIEVAL_MIN_SCORE", 0.35)

# --- Ollama / LLM ---
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
OLLAMA_TEMPERATURE = _get_float("OLLAMA_TEMPERATURE", 0.2)

# --- Session memory ---
SESSION_MAX_TURNS = _get_int("SESSION_MAX_TURNS", 4)
SESSION_TTL_MINUTES = _get_int("SESSION_TTL_MINUTES", 60)

# --- Flask ---
FLASK_HOST = os.getenv("FLASK_HOST", "127.0.0.1")
FLASK_PORT = _get_int("FLASK_PORT", 5000)
FLASK_DEBUG = os.getenv("FLASK_DEBUG", "true").lower() == "true"
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")
