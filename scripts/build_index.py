"""Entry point: clean + chunk raw pages, then embed chunks into Chroma.

Usage:
    python scripts/build_index.py
Run this after scripts/crawl_site.py, and again any time the site content
or chunking settings change.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.ingestion.pipeline import run_ingestion  # noqa: E402
from app.rag.vectorstore import add_chunks, reset_collection  # noqa: E402


def main() -> None:
    print("Cleaning and chunking raw pages...")
    chunks = run_ingestion()
    print(f"Produced {len(chunks)} chunks total.")

    print("Rebuilding the Chroma vector store...")
    reset_collection()
    add_chunks(chunks)
    print(f"Indexed {len(chunks)} chunks into Chroma. Ready for retrieval.")


if __name__ == "__main__":
    main()
