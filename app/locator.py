from app.query import query_collection


def locate_sources(
    question: str,
    collection_name: str = "second_brain",
    n_results: int = 10,
) -> list[dict]:
    results = query_collection(question, collection_name, n_results)
    grouped: dict[str, dict] = {}

    for result in results:
        key = result["source_path"]
        if key not in grouped:
            grouped[key] = {
                "file_name": result["file_name"],
                "source_path": result["source_path"],
                "extension": result["extension"],
                "pages": set(),
                "chunks": set(),
                "best_page": result.get("page_number"),
                "best_chunk_index": result["chunk_index"],
                "best_distance": result["distance"],
                "preview": result["text"][:300],
            }

        page_number = result.get("page_number")
        if page_number is not None:
            grouped[key]["pages"].add(int(page_number))

        grouped[key]["chunks"].add(int(result["chunk_index"]))

        if result["distance"] < grouped[key]["best_distance"]:
            grouped[key]["best_distance"] = result["distance"]
            grouped[key]["best_page"] = page_number
            grouped[key]["best_chunk_index"] = result["chunk_index"]
            grouped[key]["preview"] = result["text"][:300]

    locations = []

    for value in grouped.values():
        value["pages"] = sorted(value["pages"])
        value["chunks"] = sorted(value["chunks"])
        locations.append(value)

    locations.sort(
        key=lambda location: (
            location["best_distance"],
            location["source_path"].casefold(),
        )
    )

    return locations
