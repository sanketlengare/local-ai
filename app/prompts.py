def build_prompt(retrieved_chunks: list[dict], question: str) -> str:
    """
    Create a grounded RAG prompt using retrieved chunks and their metadata.
    """
    chunk_data = []

    for i, chunk in enumerate(retrieved_chunks):
        page = chunk.get("page_number")
        page_line = (
            f"Page number: {page}"
            if page is not None
            else "Page number: N/A"
        )
        citation_location = (
            f"page {page}, chunk {chunk['chunk_index']}"
            if page is not None
            else f"chunk {chunk['chunk_index']}"
        )
        citation = f"[{chunk['file_name']}, {citation_location}]"
        chunk_info = f"""Context chunk {i + 1}:
Source file: {chunk['file_name']}
{page_line}
Chunk index: {chunk['chunk_index']}
Citation: {citation}
Text:
{chunk['text']}"""
        chunk_data.append(chunk_info)

    context = "\n\n".join(chunk_data)

    return f"""
You are a helpful assistant answering questions using only the provided context.

Rules:
- Answer only using the context below.
- If the answer is not in the context, say: "I could not find this in the indexed documents."
- Keep the answer concise.
- Cite each factual claim inline using the exact citation shown for its context chunk.
- Do not add a separate explanation of which chunks you used.

Context:
{context}

Question:
{question}

Answer:
""".strip()
