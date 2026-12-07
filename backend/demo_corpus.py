from pathlib import Path
from time import perf_counter

from app.extractors import extract_document
from app.scanner import scan_folder


ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "sample_corpus"


def main() -> int:
    files = scan_folder(CORPUS)
    file_counts = {"pdf": 0, "docx": 0, "txt": 0}
    successful = 0
    failed = []
    empty = []
    total_sections = 0
    total_characters = 0

    start = perf_counter()

    for path in files:
        try:
            document = extract_document(path, CORPUS)
        except Exception as error:
            failed.append((path.relative_to(CORPUS).as_posix(), error))
            continue

        successful += 1
        file_counts[document.file_type] += 1
        total_sections += document.section_count
        total_characters += sum(len(section.text) for section in document.sections)

        if document.section_count == 0:
            empty.append(document.file_path)

    elapsed = perf_counter() - start

    print("=== CORPUS EXTRACTION ===")
    print(f"Total discovered files: {len(files)}")
    print(f"Successfully extracted files: {successful}")
    print(f"Failed files: {len(failed)}")
    print(f"Empty documents: {len(empty)}")
    print(f"PDF documents: {file_counts['pdf']}")
    print(f"DOCX documents: {file_counts['docx']}")
    print(f"TXT documents: {file_counts['txt']}")
    print(f"Total extracted sections: {total_sections}")
    print(f"Total extracted characters: {total_characters}")
    print(f"Total extraction time: {elapsed:.3f} seconds")

    for file_path, error in failed:
        print(f"Failed: {file_path}: {error}")

    for file_path in empty:
        print(f"Empty: {file_path}")

    return 1 if failed or empty else 0


if __name__ == "__main__":
    raise SystemExit(main())
