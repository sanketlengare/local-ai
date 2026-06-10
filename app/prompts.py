def build_prompt(context_chunks: list[str], question: str) -> str:
    """
    Create a grounded RAG prompt.
    """
    context = "\n\n".join(
        [f"Context chunk {i + 1}:\n{chunk}" for i, chunk in enumerate(context_chunks)]
    )

    return f"""
You are a helpful assistant answering questions using only the provided context.

Rules:
- Answer only using the context below.
- If the answer is not in the context, say: "I could not find this in the provided context."
- Keep the answer concise.
- Mention which context chunks you used.

Context:
{context}

Question:
{question}

Answer:
""".strip()