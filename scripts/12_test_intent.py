from app.intent import (
    ANSWER,
    FILE_LOOKUP,
    LIST_FILES,
    SEMANTIC_LOCATE,
    detect_intent,
)


def main() -> None:
    test_cases = [
        ("What files are indexed?", LIST_FILES),
        ("Show all files", LIST_FILES),
        ("  LIST INDEXED DOCUMENTS  ", LIST_FILES),

        ("Where is example.py?", FILE_LOOKUP),
        ("Find final.pdf", FILE_LOOKUP),
        ("Show me Python files", FILE_LOOKUP),
        ("List PDFs", FILE_LOOKUP),
        ("Do I have any Markdown files?", FILE_LOOKUP),
        ("Where is NOTE1.TXT?", FILE_LOOKUP),

        ("Where can I find dynamic programming?", SEMANTIC_LOCATE),
        ("Which lecture covers CUDA?", SEMANTIC_LOCATE),
        ("Where did we cover editing distance?", SEMANTIC_LOCATE),
        (
            "Which file discusses authentication?",
            SEMANTIC_LOCATE,
        ),
        (
            "Find information about shared memory",
            SEMANTIC_LOCATE,
        ),

        ("What is dynamic programming?", ANSWER),
        ("Explain shared memory bank conflicts", ANSWER),
        ("Summarize the CPSC 418 final exam", ANSWER),
    ]

    passed = 0

    for query, expected_intent in test_cases:
        actual_intent = detect_intent(query)
        success = actual_intent == expected_intent
        status = "PASS" if success else "FAIL"

        print(
            f"{status}: {query!r}\n"
            f"  Expected: {expected_intent}\n"
            f"  Actual:   {actual_intent}\n"
        )

        if success:
            passed += 1

    total = len(test_cases)
    print(f"Passed {passed}/{total} intent tests.")

    assert passed == total, f"{total - passed} intent tests failed."


if __name__ == "__main__":
    main()