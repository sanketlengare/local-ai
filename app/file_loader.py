from pathlib import Path

SUPPORTED_EXTENSIONS = {".txt", ".md", ".py"}

def is_supported_file(path: Path) -> bool:
    return path.suffix in SUPPORTED_EXTENSIONS

def load_files(input_path: str) -> list[dict]:
    file_path = Path(input_path)
    file_data = []
    if file_path.is_file() and is_supported_file(file_path):
            file_data.append(create_file_struct(file_path))
    elif file_path.is_dir():
        for file in file_path.rglob("*"):
            if file.is_file() and is_supported_file(file):
                    file_data.append(create_file_struct(file))
    else:
        print(f"Path {file_path} is not a valid file or directory.")
    return file_data


def create_file_struct(file_path) -> dict:
    try:
        text = file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = file_path.read_text(encoding="latin-1")
    return {
        "path": str(file_path),
        "file_name": file_path.name,
        "extension": file_path.suffix,
        "text": text,
    }