from app import file_loader, vector_store, chunking, embeddings


def build_chunk_metadata(chunk: dict) -> dict:
    """Return Chroma-compatible metadata for an indexed chunk."""
    return {
        "source_path": str(chunk.get("source_path", "")),
        "file_name": str(chunk.get("file_name", "")),
        "extension": str(chunk.get("extension", "")),
        # Chroma metadata cannot contain None. Keep a stable sentinel that
        # query/catalog parsing also understands for non-paginated files.
        "page_number": str(chunk.get("page_number")),
        "chunk_index": str(chunk.get("chunk_index", 0)),
    }


def ingest_path(
    input_path: str,
    collection_name: str = "second_brain",
    reset: bool = False,
    chunk_size: int = 1024,
    overlap: int = 128,
) -> int:
    files = file_loader.load_files(input_path)

    all_chunks = []

    for file in files:
        file_chunks = chunking.chunk_file(
            file,
            chunk_size,
            overlap,
        )
        all_chunks.extend(file_chunks)

    # Do not create or reset a collection when there is no content.
    if not all_chunks:
        return 0

    if reset:
        collection = vector_store.reset_collection(collection_name)
    else:
        collection = vector_store.get_or_create_collection(
            collection_name
        )

    for chunk in all_chunks:
        chunk_embedding = embeddings.get_embedding(chunk["text"])

        collection.add(
            ids=[chunk["id"]],
            documents=[chunk["text"]],
            embeddings=[chunk_embedding],
            metadatas=[build_chunk_metadata(chunk)],
        )

    return len(all_chunks)
