def build_prompt(retrieved_chunks: list[dict], question: str) -> str:
    """
    Create a grounded RAG prompt using retrieved chunks and their metadata.
    """
    context = "\n\n".join(
        [
            f"""Context chunk {i + 1}:
Source file: {chunk['file_name']}
Chunk index: {chunk['chunk_index']}
Text:
{chunk['text']}"""
            for i, chunk in enumerate(retrieved_chunks)
        ]
    )

    return f"""
You are a helpful assistant answering questions using only the provided context.

Rules:
- Answer only using the context below.
- If the answer is not in the context, say: "I could not find this in the indexed documents."
- Keep the answer concise.
- Cite each factual claim inline using this format:"answer text. [file_name, chunk chunk_index]"
- Do not add a separate explanation of which chunks you used.

Context:
{context}

Question:
{question}

Answer:
""".strip()