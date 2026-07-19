"""Hierarchical heading-based chunking with a recursive-split fallback.

Each cleaned section already corresponds to one heading (e.g. "Admissions
> Eligibility"). If a section's text fits within CHUNK_MAX_CHARS it becomes
one chunk as-is. If it's longer, we recursively split it into smaller
pieces with overlap so context isn't lost across a cut. Every chunk keeps
its heading breadcrumb so retrieval can show *where* an answer came from,
and so the embedded text carries topical context even for generic
sentences like "Apply before the deadline."
"""

from dataclasses import dataclass, field

from app.core.utils import slugify
from app.ingestion.clean import CleanedDocument

SENTENCE_BOUNDARY = ". "


@dataclass
class Chunk:
    chunk_id: str
    url: str
    title: str
    heading_path: list[str] = field(default_factory=list)
    text: str = ""  # raw text, shown to the user as a source excerpt
    embed_text: str = ""  # text + heading breadcrumb, used for embedding/retrieval


def chunk_document(
    doc: CleanedDocument, max_chars: int = 800, overlap: int = 100
) -> list[Chunk]:
    doc_slug = slugify(doc.url)
    chunks: list[Chunk] = []

    for section_idx, section in enumerate(doc.sections):
        breadcrumb = " > ".join(section.heading_path) if section.heading_path else doc.title
        pieces = _split_recursive(section.text, max_chars, overlap)

        for piece_idx, piece in enumerate(pieces):
            chunks.append(
                Chunk(
                    chunk_id=f"{doc_slug}-{section_idx}-{piece_idx}",
                    url=doc.url,
                    title=doc.title,
                    heading_path=section.heading_path,
                    text=piece,
                    embed_text=f"{breadcrumb}: {piece}" if breadcrumb else piece,
                )
            )

    return chunks


def _split_recursive(text: str, max_chars: int, overlap: int) -> list[str]:
    """Split text into <= max_chars pieces, preferring sentence boundaries."""
    text = text.strip()
    if len(text) <= max_chars:
        return [text] if text else []

    pieces: list[str] = []
    start = 0
    text_len = len(text)

    while start < text_len:
        end = min(start + max_chars, text_len)

        if end < text_len:
            boundary = text.rfind(SENTENCE_BOUNDARY, start, end)
            if boundary != -1 and boundary > start:
                end = boundary + len(SENTENCE_BOUNDARY)

        piece = text[start:end].strip()
        if piece:
            pieces.append(piece)

        if end >= text_len:
            break
        start = max(end - overlap, start + 1)

    return pieces
