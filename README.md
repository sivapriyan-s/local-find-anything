# Local Find Anything

Local Find Anything is a private, local-first document search project. Its goal is to help find information across personal files without sending document content to an external service.

## Current status

The folder scanner and text extractors are implemented for PDF, DOCX, and UTF-8 TXT files. A unified dispatcher selects the extractor, and a corpus demonstration checks all 60 synthetic sample documents. Automated tests cover scanning, extraction, and the combined pipeline.

Search is not implemented yet. The planned backend uses Python and FastAPI, with SQLite/FTS5 for keyword search and local embeddings with FAISS for semantic search. These are plans, not working features.

## Setup (Windows PowerShell)

From the repository root:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
```

Use an existing `.venv` if one is already set up.

## Validate the current work

From the repository root:

```powershell
.\.venv\Scripts\python.exe scripts/check_dataset.py
.\.venv\Scripts\python.exe backend/demo_corpus.py
```

From the `backend` directory:

```powershell
..\.venv\Scripts\python.exe -m pytest -v --basetemp=.pytest_tmp
```

The pytest temporary directory is disposable and ignored by Git.

## Current limitations

PDF extraction reads embedded text only; scanned images need OCR, which is not implemented. DOCX extraction reads body paragraphs and headings, not tables, headers, footers, or images. TXT extraction expects UTF-8 (with or without a BOM). There is no index, search API, or user interface yet. All sample documents are synthetic; their provenance is listed in `data/sample_corpus/SOURCES.md`.
