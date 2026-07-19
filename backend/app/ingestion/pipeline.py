"""Orchestrates: raw HTML/PDF (data/raw) -> cleaned sections (data/cleaned)
-> chunks (data/chunks). Reads the manifest written by the crawler.
"""

import json
from pathlib import Path

from app.core import config
from app.ingestion.chunk import Chunk, chunk_document
from app.ingestion.clean import CleanedDocument, clean_html, clean_pdf


def run_ingestion() -> list[Chunk]:
    manifest_path = config.RAW_DIR / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(
            f"No manifest found at {manifest_path}. Run scripts/crawl_site.py first."
        )
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    config.CLEANED_DIR.mkdir(parents=True, exist_ok=True)
    config.CHUNKS_DIR.mkdir(parents=True, exist_ok=True)

    all_chunks: list[Chunk] = []

    for entry in manifest:
        doc = _clean_entry(entry)
        if not doc.sections:
            print(f"  [skip] {doc.url} -> no extractable text")
            continue

        _save_cleaned(doc, entry["slug"])

        chunks = chunk_document(doc, config.CHUNK_MAX_CHARS, config.CHUNK_OVERLAP_CHARS)
        _save_chunks(chunks, entry["slug"])
        all_chunks.extend(chunks)
        print(f"  [ok] {doc.url} -> {len(chunks)} chunks")

    _save_all_chunks(all_chunks)
    return all_chunks


def _clean_entry(entry: dict) -> CleanedDocument:
    if entry["content_type"] == "html":
        html = Path(entry["file_path"]).read_text(encoding="utf-8")
        return clean_html(html, entry["url"])
    return clean_pdf(entry["file_path"], entry["url"], entry["title"])


def _save_cleaned(doc: CleanedDocument, slug: str) -> None:
    data = {
        "url": doc.url,
        "title": doc.title,
        "source_type": doc.source_type,
        "sections": [{"heading_path": s.heading_path, "text": s.text} for s in doc.sections],
    }
    (config.CLEANED_DIR / f"{slug}.json").write_text(json.dumps(data, indent=2), encoding="utf-8")


def _save_chunks(chunks: list[Chunk], slug: str) -> None:
    data = [chunk.__dict__ for chunk in chunks]
    (config.CHUNKS_DIR / f"{slug}.json").write_text(json.dumps(data, indent=2), encoding="utf-8")


def _save_all_chunks(chunks: list[Chunk]) -> None:
    data = [chunk.__dict__ for chunk in chunks]
    (config.CHUNKS_DIR / "all_chunks.json").write_text(
        json.dumps(data, indent=2), encoding="utf-8"
    )
