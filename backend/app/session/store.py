"""Simple in-memory per-session chat history, giving the bot short-term
memory for follow-up questions (e.g. "what about its fees?" after asking
about a department). A plain in-memory dict is enough for a local demo —
no need for a database that has to survive a server restart.
"""

import time
import uuid
from dataclasses import dataclass, field

from app.core import config


@dataclass
class Turn:
    question: str
    answer: str


@dataclass
class Session:
    turns: list[Turn] = field(default_factory=list)
    last_active: float = field(default_factory=time.time)


class SessionStore:
    def __init__(self) -> None:
        self._sessions: dict[str, Session] = {}

    def get_or_create(self, session_id: str | None) -> str:
        self._cleanup_expired()
        if session_id and session_id in self._sessions:
            return session_id
        new_id = str(uuid.uuid4())
        self._sessions[new_id] = Session()
        return new_id

    def add_turn(self, session_id: str, question: str, answer: str) -> None:
        session = self._sessions.setdefault(session_id, Session())
        session.turns.append(Turn(question, answer))
        session.turns = session.turns[-config.SESSION_MAX_TURNS :]
        session.last_active = time.time()

    def get_history_text(self, session_id: str) -> str:
        session = self._sessions.get(session_id)
        if not session or not session.turns:
            return ""
        lines = []
        for turn in session.turns:
            lines.append(f"Student: {turn.question}")
            lines.append(f"Assistant: {turn.answer}")
        return "\n".join(lines)

    def _cleanup_expired(self) -> None:
        ttl_seconds = config.SESSION_TTL_MINUTES * 60
        now = time.time()
        expired = [
            sid for sid, s in self._sessions.items() if now - s.last_active > ttl_seconds
        ]
        for sid in expired:
            del self._sessions[sid]


# One shared store for the whole Flask process.
session_store = SessionStore()
