from app.locator import locate_sources


def main():
    question = "Where can I find a python code file?"

    locations = locate_sources(
        question=question,
        collection_name="pdf_test",
        n_results=10,
    )

    print(f"Question: {question}\n")
    print("Found relevant information in:\n")

    for i, location in enumerate(locations, start=1):
        print(f"{i}. {location['file_name']}")

        if location["pages"]:
            pages = ", ".join(str(page) for page in location["pages"])
            print(f"   Pages: {pages}")
        else:
            chunks = ", ".join(str(chunk) for chunk in location["chunks"])
            print(f"   Chunks: {chunks}")

        if location["best_page"] is not None:
            print(
                f"   Best match: Page {location['best_page']}, "
                f"chunk {location['best_chunk_index']}"
            )
        else:
            print(f"   Best match: Chunk {location['best_chunk_index']}")

        print(f"   Distance: {location['best_distance']:.2f}")
        print(f"   Preview: {location['preview'][:200].replace(chr(10), ' ')}")
        print("-" * 40)


if __name__ == "__main__":
    main()