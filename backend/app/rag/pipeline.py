"""The core RAG pipeline: retrieve -> decide if it's actually relevant ->
prompt -> generate. This owns the "I don't know" fallback itself, using a
similarity threshold on retrieval, rather than trusting the LLM alone to
say "I don't know" — small local models are not reliable at refusing to
answer just because we asked them nicely.
"""

from dataclasses import dataclass

from app.core import config
from app.rag.llm import OllamaError, generate
from app.rag.prompt import build_prompt
from app.rag.retriever import RetrievedChunk, retrieve

FALLBACK_MESSAGE = (
    "I couldn't find that on the NSCET website. Please check a related page below, "
    "or contact the college office directly for the most accurate answer."
)

LLM_UNAVAILABLE_MESSAGE = (
    "The assistant is temporarily unavailable right now. Please try again in a moment."
)


@dataclass
class Source:
    title: str
    url: str


@dataclass
class AnswerResult:
    answer: str
    sources: list[Source]
    found: bool


def answer(question: str, history: str = "") -> AnswerResult:
    chunks = retrieve(question)

    if not chunks or chunks[0].score < config.RETRIEVAL_MIN_SCORE:
        return AnswerResult(
            answer=FALLBACK_MESSAGE,
            sources=_distinct_sources(chunks[:3]),
            found=False,
        )

    relevant_chunks = [c for c in chunks if c.score >= config.RETRIEVAL_MIN_SCORE]
    prompt = build_prompt(question, relevant_chunks, history)

    try:
        reply = generate(prompt)
    except OllamaError as exc:
        return AnswerResult(answer=f"{LLM_UNAVAILABLE_MESSAGE} ({exc})", sources=[], found=False)

    if not reply:
        return AnswerResult(
            answer=FALLBACK_MESSAGE, sources=_distinct_sources(chunks[:3]), found=False
        )

    return AnswerResult(answer=reply, sources=_distinct_sources(relevant_chunks), found=True)


def _distinct_sources(chunks: list[RetrievedChunk]) -> list[Source]:
    seen = set()
    sources = []
    for c in chunks:
        if c.url in seen:
            continue
        seen.add(c.url)
        sources.append(Source(title=c.title, url=c.url))
    return sources
