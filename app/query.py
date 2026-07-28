from app.embeddings import get_embedding
from app.vector_store import get_or_create_collection


def parse_optional_int(value: object) -> int | None:
    if value in {None, "", "None"}:
        return None

    return int(value)


def query_collection(question: str, collection_name: str = "second_brain", n_results: int = 5) -> list[dict]:
    if n_results <= 0:
        raise ValueError("n_results must be greater than zero")

    question_embedding = get_embedding(question)
    query_results = []

    collection = get_or_create_collection(collection_name)

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=n_results,
    )

    if not results["documents"] or not results["documents"][0]:
        return query_results

    rows = zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    )

    for doc, metadata, distance in rows:
        query_results.append({
            "text": doc,
            "source_path": metadata["source_path"],
            "file_name": metadata["file_name"],
            "extension": metadata["extension"],
            "page_number": parse_optional_int(
                metadata.get("page_number")
            ),
            "chunk_index": int(metadata["chunk_index"]),
            "distance": distance,
        })

    return query_results
