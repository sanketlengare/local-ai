from pathlib import Path

import chromadb

from app.config import CHROMA_PATH


def get_chroma_client(path: str | Path | None = None):
    chroma_path = Path(path).expanduser() if path else CHROMA_PATH
    chroma_path.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(chroma_path))


def get_or_create_collection(
    collection_name: str = "second_brain",
):
    client = get_chroma_client()
    return client.get_or_create_collection(name=collection_name)


def reset_collection(collection_name: str = "second_brain"):
    client = get_chroma_client()
    try:
        client.delete_collection(name=collection_name)
    except chromadb.errors.NotFoundError:
        pass
    return client.create_collection(name=collection_name)
