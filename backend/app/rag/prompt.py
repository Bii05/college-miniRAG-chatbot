"""Builds the prompt sent to Ollama: strict grounding instructions +
retrieved context + recent chat history + the user's question. The rules
are deliberately explicit about not using outside knowledge, since a wrong
answer about admissions or fees is the worst failure mode for this bot.
"""

from app.rag.retriever import RetrievedChunk

SYSTEM_PROMPT = """You are the official virtual assistant for NSCET (Nadar Saraswathi \
College of Engineering and Technology) website. Answer questions using ONLY the context \
below, which is extracted from the NSCET website.

Rules:
- Answer briefly, clearly, and politely. 2-4 sentences unless the question needs a list.
- Use only the information given in the context. Never use outside knowledge or guesses.
- If the context does not contain the answer, say plainly that the information isn't \
available on the website, and suggest the visitor check the related page or contact the \
college directly. Do not invent details.
- Do not mention "the context" or "the document" — answer as if you simply know it.
- Keep a friendly, professional, student-facing tone. Minimal emoji.
"""


def build_prompt(
    question: str, context_chunks: list[RetrievedChunk], history: str = ""
) -> str:
    if context_chunks:
        context_block = "\n\n".join(
            f"[Source: {c.title} - {c.heading_path or c.title}]\n{c.text}"
            for c in context_chunks
        )
    else:
        context_block = "(no relevant content found on the website)"

    history_block = f"\nRecent conversation:\n{history}\n" if history else ""

    return (
        f"{SYSTEM_PROMPT}"
        f"{history_block}"
        f"\nContext from NSCET website:\n{context_block}\n"
        f"\nQuestion: {question}\n"
        f"Answer:"
    )
