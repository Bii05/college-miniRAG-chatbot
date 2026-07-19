"""Chat API: receives a question (+ optional session_id), returns a
grounded answer with source links. This is the only endpoint the frontend
widget talks to.
"""

from flask import Blueprint, jsonify, request

from app.rag.pipeline import answer as rag_answer
from app.session.store import session_store

chat_bp = Blueprint("chat", __name__)


@chat_bp.post("/chat")
def chat():
    payload = request.get_json(silent=True) or {}
    question = (payload.get("message") or "").strip()
    session_id = payload.get("session_id")

    if not question:
        return jsonify({"error": "message is required"}), 400

    session_id = session_store.get_or_create(session_id)
    history = session_store.get_history_text(session_id)

    result = rag_answer(question, history)
    session_store.add_turn(session_id, question, result.answer)

    return jsonify(
        {
            "session_id": session_id,
            "answer": result.answer,
            "found": result.found,
            "sources": [{"title": s.title, "url": s.url} for s in result.sources],
        }
    )


@chat_bp.get("/health")
def health():
    return jsonify({"status": "ok"})
