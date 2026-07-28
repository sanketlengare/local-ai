import argparse
from pathlib import Path
import sys
from time import perf_counter


if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.file_loader import SUPPORTED_EXTENSIONS
from app.ingestion import ingest_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Ingest files into your local AI second brain.",
    )

    parser.add_argument(
        "path",
        help="Path to a file or directory to ingest.",
    )

    parser.add_argument(
        "--collection",
        default="second_brain",
        help="ChromaDB collection to ingest into (default: second_brain).",
    )

    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset the collection before ingesting (default: False).",
    )

    parser.add_argument(
        "--chunk-size",
        type=int,
        default=1024,
        help="Chunk size for text splitting (default: 1024).",
    )

    parser.add_argument(
        "--overlap",
        type=int,
        default=128,
        help="Overlap size for text splitting (default: 128).",
    )
    return parser


def validate_args(
    parser: argparse.ArgumentParser,
    args: argparse.Namespace,
) -> Path:
    if args.chunk_size <= 0:
        parser.error("--chunk-size must be greater than zero")

    if args.overlap < 0:
        parser.error("--overlap must be non-negative")

    if args.overlap >= args.chunk_size:
        parser.error("--overlap must be smaller than --chunk-size")

    input_path = Path(args.path).expanduser().resolve()

    if not input_path.exists():
        parser.error(f"path does not exist: {input_path}")

    if not input_path.is_file() and not input_path.is_dir():
        parser.error(f"path must be a file or directory: {input_path}")

    if (
        input_path.is_file()
        and input_path.suffix.lower() not in SUPPORTED_EXTENSIONS
    ):
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        parser.error(
            f"unsupported file type: {input_path.suffix or '(none)'}. "
            f"Supported types: {supported}"
        )

    return input_path


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    input_path = validate_args(parser, args)

    print(f"Ingesting: {input_path}")
    print(f"Collection: {args.collection}")
    print(f"Chunk size: {args.chunk_size}")
    print(f"Overlap: {args.overlap}")
    print(f"Reset collection: {'yes' if args.reset else 'no'}")

    start_time = perf_counter()

    try:
        total_chunks = ingest_path(
            input_path=str(input_path),
            collection_name=args.collection,
            reset=args.reset,
            chunk_size=args.chunk_size,
            overlap=args.overlap,
        )
    except RuntimeError as error:
        parser.exit(status=1, message=f"Error: {error}\n")

    elapsed = perf_counter() - start_time

    if total_chunks == 0:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        print("\nNo supported content was found.")
        print(f"Supported types: {supported}")
        return

    print("\nIngestion complete.")
    print(
        f"Indexed {total_chunks} chunks "
        f"in {elapsed:.2f} seconds."
    )


if __name__ == "__main__":
    main()
