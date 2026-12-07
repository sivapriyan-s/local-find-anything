from pathlib import Path

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def scan_folder(folder_path: str | Path) -> list[Path]:
    """
    Recursively discover supported documents inside a folder.
    Returns a sorted list of absolute file paths.
    """

    root = Path(folder_path).resolve()

    if not root.exists():
        raise FileNotFoundError(
            f"Folder not found: {root}"
        )

    if not root.is_dir():
        raise NotADirectoryError(
            f"Not a folder: {root}"
        )

    documents = []

    for path in root.rglob("*"):
        if path.is_symlink():
            continue

        if not path.is_file():
            continue

        if not path.resolve().is_relative_to(root):
            continue

        if path.name.startswith("~$"):
            continue

        if path.suffix.lower() in SUPPORTED_EXTENSIONS:
            documents.append(path)

    return sorted(documents)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    corpus = root / "data" / "sample_corpus"

    documents = scan_folder(corpus)

    print("=== FOLDER SCANNER ===")

    for document in documents:
        print(document.relative_to(corpus))

    print(f"\nTotal supported files: {len(documents)}")