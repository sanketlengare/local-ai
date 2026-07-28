import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_CHROMA_PATH = DEFAULT_DATA_DIR / "chroma"


def _configured_data_dir() -> Path:
    configured_path = os.getenv("LOCAL_AI_DATA_DIR")
    if not configured_path:
        return DEFAULT_DATA_DIR

    data_dir = Path(configured_path).expanduser()
    if not data_dir.is_absolute():
        data_dir = PROJECT_ROOT / data_dir

    return data_dir.resolve()


DATA_DIR = _configured_data_dir()
CHROMA_PATH = DATA_DIR / "chroma"

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434",
).rstrip("/")
OLLAMA_EMBED_MODEL = os.getenv(
    "OLLAMA_EMBED_MODEL",
    "nomic-embed-text",
)
OLLAMA_CHAT_MODEL = os.getenv(
    "OLLAMA_CHAT_MODEL",
    "llama3.2:3b",
)
