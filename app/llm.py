import requests

OLLAMA_GENERATE_URL = "http://localhost:11434/api/generate"
CHAT_MODEL = "llama3.2:3b"

def ask_llm(prompt: str) -> str:
    """
    Send a prompt to the local chat model using Ollama.
    """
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
    return response.json()["response"]