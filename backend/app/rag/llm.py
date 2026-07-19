"""Calls the local Ollama server to generate an answer from a prompt."""

import requests

from app.core import config


class OllamaError(RuntimeError):
    """Raised when the local Ollama server can't be reached or fails."""


def generate(prompt: str) -> str:
    try:
        response = requests.post(
            f"{config.OLLAMA_BASE_URL}/api/generate",
            json={
                "model": config.OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": config.OLLAMA_TEMPERATURE},
            },
            timeout=120,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise OllamaError(
            f"Could not reach Ollama at {config.OLLAMA_BASE_URL}. "
            f"Make sure `ollama serve` is running and `{config.OLLAMA_MODEL}` is pulled."
        ) from exc

    data = response.json()
    return data.get("response", "").strip()
