from app.answer import answer_question


def main():
    question = "What module was refactored?"

    result = answer_question(
        question=question,
        collection_name="ingestion_test",
        n_results=3,
    )

    print(f"Question: {question}\n")

    print("Answer:")
    print(result["answer"])

    print("\nRetrieved Sources::")
    for source in result["sources"]:
        print(f"- {source['file_name']} | chunk {source['chunk_index']}")


if __name__ == "__main__":
    main()