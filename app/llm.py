import requests

from app.config import OLLAMA_BASE_URL, OLLAMA_CHAT_MODEL


OLLAMA_GENERATE_URL = f"{OLLAMA_BASE_URL}/api/generate"
CHAT_MODEL = OLLAMA_CHAT_MODEL


def ask_llm(prompt: str) -> str:
    """
    Send a prompt to the local chat model using Ollama.
    """
    try:
        response = requests.post(
            OLLAMA_GENERATE_URL,
            json={
                "model": CHAT_MODEL,
                "prompt": prompt,
                "stream": False,
            },
            timeout=120,
        )
        response.raise_for_status()
    except requests.RequestException as error:
        raise RuntimeError(
            "Ollama generation request failed. Make sure Ollama is "
            f"running and the {CHAT_MODEL!r} model is installed."
        ) from error

    return response.json()["response"]
