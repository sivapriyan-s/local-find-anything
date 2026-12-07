from pathlib import Path

import pymupdf
from docx import Document

from app.schemas import (
    DocumentSection,
    ExtractedDocument,
)


def extract_pdf(
    file_path: str | Path,
    root_folder: str | Path
) -> ExtractedDocument:

    path = Path(file_path).resolve()
    root = Path(root_folder).resolve()

    if not path.is_relative_to(root):
        raise ValueError("File is outside the selected folder.")

    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Expected a PDF file.")

    sections = []

    with pymupdf.open(path) as pdf:

        if pdf.needs_pass:
            raise ValueError("Password-protected PDF is unsupported.")

        for page_number, page in enumerate(pdf, start=1):

            text = page.get_text(sort=True).strip()

            if not text:
                continue

            sections.append(
                DocumentSection(
                    text=text,
                    location_type="page",
                    location_number=page_number
                )
            )

    return ExtractedDocument(
        file_path=path.relative_to(root).as_posix(),
        file_name=path.name,
        file_type="pdf",
        sections=sections
    )


def extract_docx(
    file_path: str | Path,
    root_folder: str | Path
) -> ExtractedDocument:

    path = Path(file_path).resolve()
    root = Path(root_folder).resolve()

    if not path.is_relative_to(root):
        raise ValueError("File is outside the selected folder.")

    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    if path.suffix.lower() != ".docx":
        raise ValueError("Expected a DOCX file.")

    sections = []

    for paragraph_number, paragraph in enumerate(
        Document(path).paragraphs, start=1
    ):
        text = paragraph.text.strip()

        if not text:
            continue

        sections.append(
            DocumentSection(
                text=text,
                location_type="paragraph",
                location_number=paragraph_number
            )
        )

    return ExtractedDocument(
        file_path=path.relative_to(root).as_posix(),
        file_name=path.name,
        file_type="docx",
        sections=sections
    )


def extract_txt(
    file_path: str | Path,
    root_folder: str | Path
) -> ExtractedDocument:

    path = Path(file_path).resolve()
    root = Path(root_folder).resolve()

    if not path.is_relative_to(root):
        raise ValueError("File is outside the selected folder.")

    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    if path.suffix.lower() != ".txt":
        raise ValueError("Expected a TXT file.")

    sections = []

    for line_number, line in enumerate(
        path.read_text(encoding="utf-8-sig").splitlines(), start=1
    ):
        text = line.strip()

        if not text:
            continue

        sections.append(
            DocumentSection(
                text=text,
                location_type="line",
                location_number=line_number
            )
        )

    return ExtractedDocument(
        file_path=path.relative_to(root).as_posix(),
        file_name=path.name,
        file_type="txt",
        sections=sections
    )


def extract_document(
    file_path: str | Path,
    root_folder: str | Path
) -> ExtractedDocument:
    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        return extract_pdf(file_path, root_folder)

    if extension == ".docx":
        return extract_docx(file_path, root_folder)

    if extension == ".txt":
        return extract_txt(file_path, root_folder)

    raise ValueError(f"Unsupported file extension: {extension or '(none)'}")
