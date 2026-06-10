from app.query import query_collection


def main():
    question = "What module was refactored?"

    results = query_collection(
        question=question,
        collection_name="ingestion_test",
        n_results=3,
    )

    print(f"Question: {question}\n")

    for i, result in enumerate(results, start=1):
        print(f"Result {i}")
        print(f"File: {result['file_name']}")
        print(f"Chunk: {result['chunk_index']}")
        print(f"Distance: {result['distance']}")
        print(f"Text:\n{result['text']}")
        print("-" * 40)


if __name__ == "__main__":
    main()