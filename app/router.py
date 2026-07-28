from .intent import (
    ANSWER,
    FILE_LOOKUP,
    LIST_FILES,
    SEMANTIC_LOCATE,
    detect_intent,
    extract_file_name,
    extract_requested_extension,
)
from .answer import answer_question
from .file_catalog import (
    find_files_by_extension,
    find_files_by_name,
    list_indexed_files,
)
from .locator import locate_sources


def handle_query(
    query: str,
    collection_name: str = "second_brain",
    n_results: int = 5,
) -> dict:
    intent = detect_intent(query)

    data = []

    if intent == ANSWER:
        data = answer_question(query, collection_name, n_results)
    elif intent == SEMANTIC_LOCATE:
        data = locate_sources(query, collection_name, n_results)
    elif intent == FILE_LOOKUP:
        file_name = extract_file_name(query)
        if file_name:
            data = find_files_by_name(file_name, collection_name)
        else:
            extension = extract_requested_extension(query)
            if extension:
                data = find_files_by_extension(extension, collection_name)
    elif intent == LIST_FILES:
        data = list_indexed_files(collection_name)

    return {
        "intent": intent,
        "query": query,
        "data": data,
    }
