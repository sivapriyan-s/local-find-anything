import pymupdf
import pytest
from docx import Document

from app.extractors import extract_document
from app.scanner import scan_folder


def create_pdf(path, pages):
    with pymupdf.open() as pdf:
        for text in pages:
            page = pdf.new_page()
            if text:
                page.insert_text((50, 50), text)
        pdf.save(path)


def create_docx(path, paragraphs):
    document = Document()
    for text in paragraphs:
        document.add_paragraph(text)
    document.save(path)


def test_dispatch_pdf(tmp_path):
    path = tmp_path / "notes.pdf"
    create_pdf(path, ["PDF text"])

    document = extract_document(path, tmp_path)

    assert document.file_type == "pdf"
    assert document.file_path == "notes.pdf"
    assert document.sections[0].text == "PDF text"
    assert document.sections[0].location_type == "page"


def test_dispatch_docx(tmp_path):
    path = tmp_path / "notes.docx"
    create_docx(path, ["DOCX text"])

    document = extract_document(path, tmp_path)

    assert document.file_type == "docx"
    assert document.file_path == "notes.docx"
    assert document.sections[0].text == "DOCX text"
    assert document.sections[0].location_type == "paragraph"


def test_dispatch_txt(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("TXT text", encoding="utf-8")

    document = extract_document(path, tmp_path)

    assert document.file_type == "txt"
    assert document.file_path == "notes.txt"
    assert document.sections[0].text == "TXT text"
    assert document.sections[0].location_type == "line"


def test_uppercase_extensions(tmp_path):
    pdf_path = tmp_path / "notes.PDF"
    docx_path = tmp_path / "notes.DoCx"
    txt_path = tmp_path / "notes.TXT"
    create_pdf(pdf_path, ["PDF text"])
    create_docx(docx_path, ["DOCX text"])
    txt_path.write_text("TXT text", encoding="utf-8")

    assert extract_document(pdf_path, tmp_path).file_type == "pdf"
    assert extract_document(docx_path, tmp_path).file_type == "docx"
    assert extract_document(txt_path, tmp_path).file_type == "txt"


def test_unsupported_extension(tmp_path):
    path = tmp_path / "notes.jpg"
    path.write_bytes(b"image")

    with pytest.raises(ValueError, match="Unsupported file extension: .jpg"):
        extract_document(path, tmp_path)


def test_missing_supported_files(tmp_path):
    for extension in ("pdf", "docx", "txt"):
        with pytest.raises(FileNotFoundError):
            extract_document(tmp_path / f"missing.{extension}", tmp_path)


def test_files_outside_root(tmp_path):
    selected = tmp_path / "selected"
    selected.mkdir()

    pdf_path = tmp_path / "outside.pdf"
    docx_path = tmp_path / "outside.docx"
    txt_path = tmp_path / "outside.txt"
    create_pdf(pdf_path, ["Private PDF"])
    create_docx(docx_path, ["Private DOCX"])
    txt_path.write_text("Private TXT", encoding="utf-8")

    for path in (pdf_path, docx_path, txt_path):
        with pytest.raises(ValueError, match="outside the selected folder"):
            extract_document(path, selected)


def test_scan_and_dispatch_nested_files(tmp_path):
    pdf_folder = tmp_path / "pdf" / "nested"
    docx_folder = tmp_path / "docx"
    txt_folder = tmp_path / "txt" / "nested"
    for folder in (pdf_folder, docx_folder, txt_folder):
        folder.mkdir(parents=True)

    create_pdf(pdf_folder / "notes.pdf", ["PDF text"])
    create_docx(docx_folder / "notes.docx", ["DOCX text"])
    (txt_folder / "notes.txt").write_text("TXT text", encoding="utf-8")
    (tmp_path / "skip.jpg").touch()

    documents = [extract_document(path, tmp_path) for path in scan_folder(tmp_path)]

    assert len(documents) == 3
    assert {document.file_type for document in documents} == {"pdf", "docx", "txt"}
    assert {document.file_path for document in documents} == {
        "pdf/nested/notes.pdf", "docx/notes.docx", "txt/nested/notes.txt"
    }
    assert all(document.section_count == 1 for document in documents)


def test_tamil_survives_pipeline(tmp_path):
    folder = tmp_path / "tamil"
    folder.mkdir()
    text = "\u0ba4\u0bae\u0bbf\u0bb4\u0bcd \u0b95\u0bb2\u0bcd\u0bb5\u0bbf"
    (folder / "education.txt").write_text(text, encoding="utf-8")

    documents = [extract_document(path, tmp_path) for path in scan_folder(tmp_path)]

    assert len(documents) == 1
    assert documents[0].file_path == "tamil/education.txt"
    assert documents[0].sections[0].text == text


def test_original_locations_survive_dispatch(tmp_path):
    pdf_path = tmp_path / "notes.pdf"
    docx_path = tmp_path / "notes.docx"
    txt_path = tmp_path / "notes.txt"
    create_pdf(pdf_path, ["First", "", "Third"])
    create_docx(docx_path, ["First", " ", "Third"])
    txt_path.write_text("First\n\nThird", encoding="utf-8")

    for path, location_type in (
        (pdf_path, "page"),
        (docx_path, "paragraph"),
        (txt_path, "line")
    ):
        document = extract_document(path, tmp_path)
        assert [section.location_number for section in document.sections] == [1, 3]
        assert [section.location_type for section in document.sections] == [
            location_type, location_type
        ]
