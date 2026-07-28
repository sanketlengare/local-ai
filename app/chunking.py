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

    page_number = file.get("page_number")
    page_part = f"page_{page_number}" if page_number is not None else "page_none"

    for i, chunk in enumerate(chunks):
        file_chunks.append({
            "id": f"{file['path']}::{page_part}::chunk_{i}",
            "text": chunk,
            "source_path": file["path"],
            "file_name": file["file_name"],
            "extension": file["extension"],
            "page_number": page_number,
            "chunk_index": i,
        })

    return file_chunks
