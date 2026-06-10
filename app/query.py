from app.embeddings import get_embedding
from app.vector_store import get_or_create_collection

def query_collection(question: str, collection_name: str = "second_brain", n_results: int = 5) -> list[dict]:
    question_embedding = get_embedding(question)
    query_results = []

    collection = get_or_create_collection(collection_name)

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=n_results,
    )
    
    if not results["documents"] or not results["documents"][0]:
        return query_results
    
    for doc, metadata, distance in zip(results["documents"][0], results["metadatas"][0], results["distances"][0]):
        query_results.append({
            "text": doc,
            "source_path": metadata["source_path"],
            "file_name": metadata["file_name"],
            "extension": metadata["extension"],
            "chunk_index": metadata["chunk_index"],
            "distance": distance,
        })

    return query_results