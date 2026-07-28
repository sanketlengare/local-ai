from app.vector_store import get_or_create_collection


def parse_optional_int(value: object) -> int | None:
    if value is None:
        return None

    if isinstance(value, str):
        value = value.strip()

    if value == "" or str(value).casefold() == "none":
        return None

    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def list_indexed_files(collection_name: str = "second_brain") -> list[dict]:
    collection = get_or_create_collection(collection_name)
    data = collection.get(include=["metadatas"])

    grouped: dict[str, dict] = {}

    for metadata in data.get("metadatas") or []:
        if not metadata:
            continue

        source_path = metadata.get("source_path")
        file_name = metadata.get("file_name")

        if not source_path or not file_name:
            continue

        key = source_path

        if key not in grouped:
            grouped[key] = {
                "file_name": file_name,
                "source_path": source_path,
                "extension": metadata.get("extension", ""),
                "pages": set(),
                "chunks": set(),
            }

        page_number = parse_optional_int(metadata.get("page_number"))
        if page_number is not None:
            grouped[key]["pages"].add(page_number)

        chunk_index = parse_optional_int(metadata.get("chunk_index"))
        if chunk_index is not None:
            grouped[key]["chunks"].add(chunk_index)

    indexed_files = []

    for item in grouped.values():
        item["pages"] = sorted(item["pages"])
        item["chunks"] = sorted(item["chunks"])
        indexed_files.append(item)

    indexed_files.sort(key=lambda file: file["source_path"])

    return indexed_files


def find_files_by_name(
    file_name: str,
    collection_name: str = "second_brain",
) -> list[dict]:
    query = file_name.strip().casefold()
    if not query:
        return []

    indexed_files = list_indexed_files(collection_name)

    return [
        file_info
        for file_info in indexed_files
        if query in file_info["file_name"].casefold()
    ]


def find_files_by_extension(
    extension: str,
    collection_name: str = "second_brain",
) -> list[dict]:
    extension = extension.strip().casefold()
    if not extension:
        return []

    indexed_files = list_indexed_files(collection_name)

    if not extension.startswith("."):
        extension = "." + extension

    return [
        file_info
        for file_info in indexed_files
        if file_info["extension"]
        and file_info["extension"].casefold() == extension
    ]
