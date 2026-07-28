import argparse
from pathlib import Path
import sys


if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.intent import (
    ANSWER,
    FILE_LOOKUP,
    LIST_FILES,
    SEMANTIC_LOCATE,
)
from app.router import handle_query


def format_source_location(
    page_number: int | None,
    chunk_index: int,
) -> str:
    if page_number is not None:
        return f"Page {page_number}, Chunk {chunk_index}"

    return f"Chunk {chunk_index}"


def format_answer(data: dict) -> None:
    print("\nAnswer:")
    print(data.get("answer", "No answer was returned."))

    sources = data.get("sources", [])

    if not sources:
        return

    print("\nRetrieved sources:")

    for source in sources:
        location = format_source_location(
            page_number=source.get("page_number"),
            chunk_index=source["chunk_index"],
        )

        print(f"- {source['file_name']} — {location}")
        print(f"  Path: {source['source_path']}")


def format_locations(locations: list[dict]) -> None:
    if not locations:
        print("\nNo matching locations were found.")
        return

    print("\nFound relevant information in:")

    for index, location in enumerate(locations, start=1):
        print(f"\n{index}. {location['file_name']}")
        print(f"   Path: {location['source_path']}")
        print(f"   Type: {location['extension']}")

        pages = location.get("pages", [])
        chunks = location.get("chunks", [])

        if pages:
            page_text = ", ".join(str(page) for page in pages)
            print(f"   Matching pages: {page_text}")
        elif chunks:
            chunk_text = ", ".join(str(chunk) for chunk in chunks)
            print(f"   Matching chunks: {chunk_text}")

        best_location = format_source_location(
            page_number=location.get("best_page"),
            chunk_index=location["best_chunk_index"],
        )

        print(f"   Best match: {best_location}")
        print(f"   Distance: {location['best_distance']:.2f}")

        preview = " ".join(location.get("preview", "").split())

        if preview:
            print(f"   Preview: {preview}")


def format_files(files: list[dict], heading: str) -> None:
    if not files:
        print("\nNo matching indexed files were found.")
        return

    print(f"\n{heading}:")

    for index, file_info in enumerate(files, start=1):
        print(f"\n{index}. {file_info['file_name']}")
        print(f"   Path: {file_info['source_path']}")
        print(f"   Type: {file_info['extension']}")

        pages = file_info.get("pages", [])
        chunks = file_info.get("chunks", [])

        if pages:
            page_text = ", ".join(str(page) for page in pages)
            print(f"   Indexed pages: {page_text}")
        elif chunks:
            chunk_text = ", ".join(str(chunk) for chunk in chunks)
            print(f"   Indexed chunks: {chunk_text}")


def display_result(result: dict) -> None:
    intent = result["intent"]
    data = result["data"]

    if intent == ANSWER:
        format_answer(data)
    elif intent == SEMANTIC_LOCATE:
        format_locations(data)
    elif intent == FILE_LOOKUP:
        format_files(data, heading="Found files")
    elif intent == LIST_FILES:
        format_files(data, heading="Indexed files")
    else:
        raise ValueError(f"Unsupported query intent: {intent}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Query your local AI second brain.",
    )

    parser.add_argument(
        "query",
        nargs="?",
        help="Question or file-search request to process.",
    )

    parser.add_argument(
        "--collection",
        default="second_brain",
        help="ChromaDB collection to query (default: second_brain).",
    )

    parser.add_argument(
        "--n-results",
        "--n_results",
        dest="n_results",
        type=int,
        default=5,
        help="Maximum retrieval results (default: 5).",
    )

    parser.add_argument(
        "-i",
        "--interactive",
        action="store_true",
        help="Start an interactive query session.",
    )

    return parser


def process_query(
    query: str,
    collection_name: str,
    n_results: int,
) -> bool:
    try:
        result = handle_query(
            query=query,
            collection_name=collection_name,
            n_results=n_results,
        )
    except RuntimeError as error:
        print(f"Error: {error}")
        return False

    display_result(result)
    return True


def run_interactive(
    collection_name: str,
    n_results: int,
) -> None:
    print("\nLocal AI Second Brain")
    print(f"Collection: {collection_name}")
    print("Type /help for instructions or /exit to quit.")

    exit_commands = {
        "/exit",
        "/quit",
        "exit",
        "quit",
    }

    while True:
        try:
            query = input("\nbrain> ").strip()
        except EOFError:
            print("\nGoodbye.")
            break
        except KeyboardInterrupt:
            print("\nGoodbye.")
            break

        if not query:
            continue

        normalized_query = query.lower()

        if normalized_query in exit_commands:
            print("Goodbye.")
            break

        if normalized_query == "/help":
            print(
                "\nAvailable commands:\n"
                "  /help   Show these instructions\n"
                "  /exit   Exit interactive mode\n"
                "  /quit   Exit interactive mode\n"
                "\nExample queries:\n"
                "  What files are indexed?\n"
                "  Where is example.py?\n"
                "  Where can I find dynamic programming?\n"
                "  What does the exam say about shared memory?"
            )
            continue

        process_query(
            query=query,
            collection_name=collection_name,
            n_results=n_results,
        )


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.n_results <= 0:
        parser.error("--n-results must be greater than zero")

    if args.interactive and args.query:
        parser.error(
            "Provide either a query or --interactive, not both."
        )

    if not args.interactive and not args.query:
        parser.error(
            "Provide a query or use --interactive."
        )

    if args.interactive:
        run_interactive(
            collection_name=args.collection,
            n_results=args.n_results,
        )
        return

    success = process_query(
        query=args.query,
        collection_name=args.collection,
        n_results=args.n_results,
    )

    if not success:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
