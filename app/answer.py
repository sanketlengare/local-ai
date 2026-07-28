from app.query import query_collection
from app.prompts import build_prompt
from app.llm import ask_llm


def answer_question(question: str, collection_name: str = "second_brain", n_results: int = 5) -> dict:
    results = query_collection(question, collection_name, n_results)

    if not results:
        return {
            "answer": "I could not find this in the indexed documents.",
            "sources": [],
            "retrieved_chunks": [],
        }

    prompt = build_prompt(results, question)
    answer = ask_llm(prompt)

    sources = []
    for result in results:
        source_info = {
            "file_name": result["file_name"],
            "source_path": result["source_path"],
            "page_number": result.get("page_number"),
            "chunk_index": result["chunk_index"],
        }
        sources.append(source_info)

    return {
        "answer": answer,
        "sources": sources,
        "retrieved_chunks": results,
    }
