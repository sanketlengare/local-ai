def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> list[str]:
    
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")
    if overlap < 0:
        raise ValueError("overlap must be non-negative")
    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")
    
    chunks = []
    start = 0
    step = chunk_size - overlap
    
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        if chunk.strip():
            chunks.append(chunk)
        start += step
        
    return chunks


def chunk_file(file: dict, chunk_size: int = 500, overlap: int = 100) -> list[dict]:
    text = file.get("text", "")
    chunks = chunk_text(text, chunk_size, overlap)
    file_chunks = []

    for i, chunk in enumerate(chunks):
        file_chunks.append({
            "id": f"{file['path']}::chunk_{i}",
            "text": chunk,
            "source_path": file["path"],
            "file_name": file["file_name"],
            "extension": file["extension"],
            "chunk_index": i,
        })

    return file_chunks