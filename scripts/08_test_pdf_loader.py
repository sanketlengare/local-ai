from app.file_loader import load_files


def main():
    files = load_files("sample_docs")

    for file in files:
        print(f"File: {file['file_name']}")
        print(f"Extension: {file['extension']}")
        print(f"Page: {file['page_number']}")
        print(f"Text preview: {file['text'][:300]}")
        print("-" * 40)


if __name__ == "__main__":
    main()