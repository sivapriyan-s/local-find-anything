from pathlib import Path
from collections import Counter
import json
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "sample_corpus"
QUERY_FILE = ROOT / "data" / "eval" / "queries.json"

SUPPORTED = {".pdf", ".docx", ".txt"}

EXPECTED_COUNTS = {
    "keyword": 5,
    "semantic": 7,
    "tamil": 3,
    "tanglish": 3,
    "no_answer": 2
}


def validate():
    errors = []

    files = [
        path for path in CORPUS.rglob("*")
        if path.is_file()
        and path.suffix.lower() in SUPPORTED
    ]

    file_counts = Counter(
        path.suffix.lower() for path in files
    )

    print("=== DATASET SUMMARY ===")
    print(f"PDF files: {file_counts['.pdf']}")
    print(f"DOCX files: {file_counts['.docx']}")
    print(f"TXT files: {file_counts['.txt']}")
    print(f"Total files: {len(files)}")

    if len(files) < 60:
        errors.append("Dataset must contain at least 60 files.")

    if not (CORPUS / "SOURCES.md").is_file():
        errors.append("SOURCES.md is missing.")

    with QUERY_FILE.open(encoding="utf-8-sig") as file:
        queries = json.load(file)

    if not isinstance(queries, list):
        print("[FAIL] queries.json must contain a JSON list.")
        return False

    ids = set()
    query_counts = Counter()
    page_queries = 0

    for item in queries:
        query_id = item["id"]
        query_type = item["type"]
        expected = item["expected"]

        if query_id in ids:
            errors.append(f"Duplicate query ID: {query_id}")

        ids.add(query_id)
        query_counts[query_type] += 1

        if not item["query"].strip():
            errors.append(f"Query {query_id} is empty.")

        if query_type == "no_answer":
            if expected:
                errors.append(
                    f"Query {query_id}: no_answer must have empty expected."
                )
        elif not expected:
            errors.append(
                f"Query {query_id}: expected files are missing."
            )

        if "page" in item:
            page_queries += 1

        for relative_path in expected:
            path = (CORPUS / relative_path).resolve()

            if not path.is_relative_to(CORPUS.resolve()):
                errors.append(
                    f"Query {query_id}: Invalid file path."
                )
                continue

            if not path.is_file():
                errors.append(
                    f"Query {query_id}: Missing file {relative_path}"
                )
                continue

            if path.suffix.lower() not in SUPPORTED:
                errors.append(
                    f"Query {query_id}: Unsupported file type."
                )

            if "page" in item:
                page = item["page"]

                if path.suffix.lower() != ".pdf":
                    errors.append(
                        f"Query {query_id}: Page number requires a PDF."
                    )
                    continue

                with pymupdf.open(path) as pdf:
                    if type(page) is not int or not 1 <= page <= len(pdf):
                        errors.append(
                            f"Query {query_id}: Invalid page {page}"
                        )

    print("\n=== QUERY SUMMARY ===")

    for query_type, required in EXPECTED_COUNTS.items():
        actual = query_counts[query_type]

        print(f"{query_type}: {actual}/{required}")

        if actual != required:
            errors.append(
                f"Incorrect count for {query_type}."
            )

    print(f"Total queries: {len(queries)}")
    print(f"Page-level queries: {page_queries}")

    if len(queries) != 20:
        errors.append("Exactly 20 queries are required.")

    if page_queries != 8:
        errors.append("Exactly 8 page-level queries are expected.")

    print("\n=== VALIDATION RESULT ===")

    if errors:
        for error in errors:
            print(f"[FAIL] {error}")

        return False

    print("[PASS] Dataset validation successful.")
    return True


if __name__ == "__main__":
    raise SystemExit(0 if validate() else 1)