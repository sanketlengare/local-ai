import requests

from app.config import OLLAMA_BASE_URL, OLLAMA_EMBED_MODEL


OLLAMA_EMBED_URL = f"{OLLAMA_BASE_URL}/api/embeddings"
EMBED_MODEL = OLLAMA_EMBED_MODEL


def get_embedding(text: str) -> list[float]:
    """
    Convert text into an embedding vector using Ollama.
    """
    try:
        response = requests.post(
            OLLAMA_EMBED_URL,
            json={
                "model": EMBED_MODEL,
                "prompt": text,
            },
            timeout=60,
        )
        response.raise_for_status()
    except requests.RequestException as error:
        raise RuntimeError(
            "Ollama embedding request failed. Make sure Ollama is "
            f"running and the {EMBED_MODEL!r} model is installed."
        ) from error

    return response.json()["embedding"]
