
import chromadb
from chromadb.config import Settings

from app.embeddings import get_embedding
from app.llm import ask_llm
from app.prompts import build_prompt
from app.vector_store import get_or_create_collection



def main():
    notes = [
        {
            "id": "note_1",
            "text": "Sanket is building a Local AI Second Brain project.",
            "source": "project_overview.md",
        },
        {
            "id": "note_2",
            "text": "The system should run fully offline using Ollama for local language model inference.",
            "source": "architecture.md",
        },
        {
            "id": "note_3",
            "text": "ChromaDB will store document embeddings and allow semantic similarity search.",
            "source": "vector_database.md",
        },
        {
            "id": "note_4",
            "text": "RAG stands for Retrieval-Augmented Generation. It retrieves relevant context before generating an answer.",
            "source": "rag_notes.md",
        },
        {
            "id": "note_5",
            "text": "The final app should cite source files in its answers so users can verify where information came from.",
            "source": "source_attribution.md",
        },
    ]

    print("Setting up ChromaDB collection...")

    collection = get_or_create_collection(collection_name="rag_demo")

    print("Embedding and storing notes...")

    for note in notes:
        embedding = get_embedding(note["text"])

        collection.add(
            ids=[note["id"]],
            documents=[note["text"]],
            embeddings=[embedding],
            metadatas=[
                {
                    "source": note["source"],
                }
            ],
        )

    question = "What is Sanket building, and why does it use ChromaDB?"

    print("\nUser question:")
    print(question)

    print("\nRetrieving relevant notes...")

    question_embedding = get_embedding(question)

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=3,
    )

    retrieved_docs = results["documents"][0]
    retrieved_metadatas = results["metadatas"][0]

    print("\nRetrieved context:")
    for i, doc in enumerate(retrieved_docs):
        source = retrieved_metadatas[i]["source"]
        print(f"\nChunk {i + 1} from {source}:")
        print(doc)

    prompt = build_prompt(retrieved_docs, question)

    print("\nSending prompt to local LLM...\n")

    answer = ask_llm(prompt)

    print("Answer:")
    print(answer)

    print("\nSources:")
    for i, metadata in enumerate(retrieved_metadatas):
        print(f"{i + 1}. {metadata['source']}")


if __name__ == "__main__":
    main()