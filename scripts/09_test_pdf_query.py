from app.query import query_collection


def main():
    question = "Where is dynamic programming discussed?"

    results = query_collection(
        question=question,
        collection_name="pdf_test",
        n_results=5,
    )

    print(f"Question: {question}\n")

    for i, result in enumerate(results, start=1):
        page = result.get("page_number")
        page_display = f"Page {page}" if page is not None else f"Chunk {result['chunk_index']}"

        print(f"Result {i}")
        print(f"File: {result['file_name']}")
        print(f"Location: {page_display}, chunk {result['chunk_index']}")
        print(f"Distance: {result['distance']}")
        print(f"Text preview:\n{result['text'][:500]}")
        print("-" * 40)


if __name__ == "__main__":
    main()