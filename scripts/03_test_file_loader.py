from app.file_loader import load_files


def main():
    file_path = "sample_docs"
    loaded_files = load_files(file_path)

    print(f"Loaded {len(loaded_files)} files from '{file_path}':\n")
    for file in loaded_files:
        print(f"Path: {file['path']}")
        print(f"File Name: {file['file_name']}")
        print(f"Extension: {file['extension']}")
        print(f"Text Content:\n{file['text']}\n")
        print("-" * 40)
        

if __name__ == "__main__":
    main()