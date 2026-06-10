from app import file_loader, vector_store, chunking, embeddings


def ingest_path(input_path: str, collection_name: str = "second_brain", reset: bool = False, chunk_size: int = 1024, overlap: int = 128) -> int:
    files = file_loader.load_files(input_path)
    
    if reset:
        collection = vector_store.reset_collection(collection_name)
    else:
        collection = vector_store.get_or_create_collection(collection_name)
    total_chunks = 0
    
    for file in files:
        file_chunks = chunking.chunk_file(file, chunk_size, overlap)
        for chunk in file_chunks:
            chunk_embedding = embeddings.get_embedding(chunk["text"])
            collection.add(
                ids=[chunk["id"]],
                documents=[chunk["text"]],
                metadatas=[{
                    "source_path": chunk["source_path"],
                    "file_name": chunk["file_name"],
                    "extension": chunk["extension"],
                    "chunk_index": chunk["chunk_index"],
                }],
                embeddings=[chunk_embedding]
            )
            total_chunks += 1
            
    return total_chunks
            
        