from app.intent import FILE_LOOKUP, LIST_FILES, SEMANTIC_LOCATE
from app.router import handle_query


def main() -> None:
    collection_name = "pdf_test"

    test_cases = [
        ("What files are indexed?", LIST_FILES),
        ("Where is example.py?", FILE_LOOKUP),
        ("Where is NOTE1.TXT?", FILE_LOOKUP),
        ("Show me Python files", FILE_LOOKUP),
        ("List PDFs", FILE_LOOKUP),
        ("Where can I find dynamic programming?", SEMANTIC_LOCATE),
    ]

    for query, expected_intent in test_cases:
        result = handle_query(
            query=query,
            collection_name=collection_name,
            n_results=5,
        )

        actual_intent = result["intent"]
        print(f"{query!r} → {actual_intent}")

        assert actual_intent == expected_intent
        assert result["query"] == query
        assert "data" in result

    print(f"Passed {len(test_cases)}/{len(test_cases)} router tests.")


if __name__ == "__main__":
    main()