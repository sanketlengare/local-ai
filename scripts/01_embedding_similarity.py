import requests
import numpy as np


OLLAMA_EMBED_URL = "http://localhost:11434/api/embeddings"
EMBED_MODEL = "nomic-embed-text"


def get_embedding(text: str) -> np.ndarray:
    """
    Sends text to Ollama's embedding model and returns the embedding vector.
    """
    response = requests.post(
        OLLAMA_EMBED_URL,
        json={
            "model": EMBED_MODEL,
            "prompt": text,
        },
        timeout=30,
    )

    response.raise_for_status()
    data = response.json()

    return np.array(data["embedding"], dtype=np.float32)


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """
    Computes cosine similarity between two vectors.
    """
    dot_product = np.dot(a, b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot_product / (norm_a * norm_b)


def main():
    sentence_a = "I like building AI tools."
    sentence_b = "I enjoy creating machine learning applications."
    sentence_c = "The bus arrived late today."

    embedding_a = get_embedding(sentence_a)
    embedding_b = get_embedding(sentence_b)
    embedding_c = get_embedding(sentence_c)

    sim_ab = cosine_similarity(embedding_a, embedding_b)
    sim_ac = cosine_similarity(embedding_a, embedding_c)
    sim_bc = cosine_similarity(embedding_b, embedding_c)

    print("Cosine Similarities:")
    print(f"A ↔ B: {sim_ab:.4f}")
    print(f"A ↔ C: {sim_ac:.4f}")
    print(f"B ↔ C: {sim_bc:.4f}")

    print("\nSentences:")
    print(f"A: {sentence_a}")
    print(f"B: {sentence_b}")
    print(f"C: {sentence_c}")


if __name__ == "__main__":
    main()