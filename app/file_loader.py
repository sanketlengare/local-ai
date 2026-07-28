from pathlib import Path

from pypdf import PdfReader


SUPPORTED_EXTENSIONS = {".txt", ".md", ".py", ".pdf"}


def is_supported_file(path: Path) -> bool:
    return path.suffix.lower() in SUPPORTED_EXTENSIONS


def load_files(input_path: str) -> list[dict]:
    file_path = Path(input_path)
    file_data = []

    if file_path.is_file():
        if is_supported_file(file_path):
            file_data.extend(load_single_file(file_path))
    elif file_path.is_dir():
        for file in sorted(file_path.rglob("*")):
            if file.is_file() and is_supported_file(file):
                file_data.extend(load_single_file(file))
    else:
        print(f"Path {file_path} is not a valid file or directory.")

    return file_data


def create_file_struct(file_path: Path) -> dict:
    try:
        text = file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = file_path.read_text(encoding="latin-1")
    return {
        "path": str(file_path),
        "file_name": file_path.name,
        "extension": file_path.suffix.lower(),
        "text": text,
        "page_number": None,
    }

def load_pdf(file_path: Path) -> list[dict]:
    reader = PdfReader(str(file_path))
    pages = []

    for page_num, page in enumerate(reader.pages):
        text = page.extract_text() or ""

        if not text.strip():
            continue

        pages.append({
            "path": str(file_path),
            "file_name": file_path.name,
            "extension": file_path.suffix.lower(),
            "text": text,
            "page_number": page_num + 1,
        })
    return pages


def load_single_file(file_path: Path) -> list[dict]:
    if file_path.suffix.lower() == ".pdf":
        return load_pdf(file_path)

    return [create_file_struct(file_path)]
