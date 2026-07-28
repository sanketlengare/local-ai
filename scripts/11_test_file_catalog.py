from app.file_catalog import (
    list_indexed_files,
    find_files_by_name,
    find_files_by_extension,
)


def print_files(files):
    for file in files:
        print(f"File: {file['file_name']}")
        print(f"Path: {file['source_path']}")
        print(f"Extension: {file['extension']}")

        if file["pages"]:
            print(f"Pages: {file['pages']}")
        else:
            print(f"Chunks: {file['chunks']}")

        print("-" * 40)


def main():
    collection_name = "pdf_test"

    print("All indexed files:")
    print_files(list_indexed_files(collection_name))

    print("\nFind by name: example.py")
    print_files(find_files_by_name("example.py", collection_name))

    print("\nFind by extension: .py")
    print_files(find_files_by_extension(".py", collection_name))

    print("\nFind by extension: .pdf")
    print_files(find_files_by_extension(".pdf", collection_name))


if __name__ == "__main__":
    main()