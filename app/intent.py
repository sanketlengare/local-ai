import re


ANSWER = "answer"
SEMANTIC_LOCATE = "semantic_locate"
FILE_LOOKUP = "file_lookup"
LIST_FILES = "list_files"


SUPPORTED_FILE_EXTENSIONS = {
    ".pdf",
    ".py",
    ".md",
    ".txt",
}


SEMANTIC_LOCATE_PHRASES = {
    "where can i find",
    "where is",
    "where did we cover",
    "where do we cover",
    "where was this covered",
    "which file covers",
    "which file contains",
    "which file discusses",
    "which file talks about",
    "which lecture covers",
    "which lecture discusses",
    "which lecture talks about",
    "find information about",
    "find info about",
    "where is information about",
}

FILE_TYPE_TO_EXTENSION = {
    "python": ".py",
    "py": ".py",
    "pdf": ".pdf",
    "pdfs": ".pdf",
    "markdown": ".md",
    "md": ".md",
    "text": ".txt",
    "txt": ".txt",
}


FILE_LOOKUP_CUES = {
    "do i have",
    "find",
    "list",
    "locate",
    "show",
    "where are",
    "where is",
}


def normalize_query(query: str) -> str:
    return " ".join(query.casefold().split())


def contains_phrase(query: str, phrase: str) -> bool:
    query = normalize_query(query)
    phrase = normalize_query(phrase)
    pattern = rf"(?<!\w){re.escape(phrase)}(?!\w)"
    return re.search(pattern, query) is not None


def extract_file_name(query: str) -> str | None:
    normalized_query = normalize_query(query)
    tokens = re.findall(r"[\w.-]+", normalized_query)

    for token in tokens:
        token = token.rstrip(".")

        for extension in SUPPORTED_FILE_EXTENSIONS:
            stem = token.removesuffix(extension).strip(".")
            if token.endswith(extension) and stem:
                return token

    return None


def extract_requested_extension(query: str) -> str | None:
    normalized_query = normalize_query(query)

    for file_type, extension in FILE_TYPE_TO_EXTENSION.items():
        if contains_phrase(normalized_query, file_type):
            return extension

    return None


def is_list_files_query(query: str) -> bool:
    query = normalize_query(query)
    patterns = (
        r"\b(?:list|show)(?:\s+me)?(?:\s+all)?"
        r"(?:\s+indexed)?\s+(?:files|documents)\b",
        r"\b(?:what|which)\s+(?:files|documents)\s+are\s+indexed\b",
    )
    return any(re.search(pattern, query) for pattern in patterns)


def contains_supported_filename(query: str) -> bool:
    """
    Detect filename-like tokens such as example.py or final.pdf.

    The regular expression extracts words while allowing dots,
    hyphens, and underscores inside filenames.
    """
    return extract_file_name(query) is not None


def is_file_lookup_query(query: str) -> bool:
    if contains_supported_filename(query):
        return True

    if extract_requested_extension(query) is None:
        return False

    normalized_query = normalize_query(query)
    if normalized_query in FILE_TYPE_TO_EXTENSION:
        return True

    return any(
        contains_phrase(normalized_query, cue)
        for cue in FILE_LOOKUP_CUES
    )


def is_semantic_locate_query(query: str) -> bool:
    return any(
        contains_phrase(query, phrase)
        for phrase in SEMANTIC_LOCATE_PHRASES
    )


def detect_intent(query: str) -> str:
    normalized_query = normalize_query(query)

    if is_list_files_query(normalized_query):
        return LIST_FILES

    # This must come before semantic location because a query such as
    # "Find final.pdf" contains a location verb but names a specific file.
    if is_file_lookup_query(normalized_query):
        return FILE_LOOKUP

    if is_semantic_locate_query(normalized_query):
        return SEMANTIC_LOCATE

    return ANSWER
