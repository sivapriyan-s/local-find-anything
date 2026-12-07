import pytest
import pymupdf
from docx import Document

from app.extractors import extract_docx, extract_pdf, extract_txt


def create_pdf(path, pages):
    with pymupdf.open() as pdf:
        for text in pages:
            page = pdf.new_page()

            if text:
                page.insert_text((50, 50), text)

        pdf.save(path)


def test_pdf_extraction(tmp_path):
    path = tmp_path / "notes.pdf"

    create_pdf(path, ["Python programming"])

    document = extract_pdf(path, tmp_path)

    assert document.file_name == "notes.pdf"
    assert document.file_type == "pdf"
    assert document.section_count == 1
    assert document.sections[0].text == "Python programming"


def test_multiple_pages(tmp_path):
    path = tmp_path / "notes.pdf"

    create_pdf(path, [
        "First page",
        "Second page",
        "Third page"
    ])

    document = extract_pdf(path, tmp_path)

    assert document.section_count == 3

    assert [
        section.location_number
        for section in document.sections
    ] == [1, 2, 3]


def test_empty_page_preserves_number(tmp_path):
    path = tmp_path / "notes.pdf"

    create_pdf(path, [
        "First page",
        "",
        "Third page"
    ])

    document = extract_pdf(path, tmp_path)

    assert document.section_count == 2
    assert document.sections[1].location_number == 3
    assert document.sections[1].text == "Third page"


def test_blank_pdf(tmp_path):
    path = tmp_path / "blank.pdf"

    create_pdf(path, ["", ""])

    document = extract_pdf(path, tmp_path)

    assert document.section_count == 0
    assert document.full_text == ""


def test_relative_path(tmp_path):
    nested = tmp_path / "pdf"
    nested.mkdir()

    path = nested / "notes.pdf"

    create_pdf(path, ["Sample text"])

    document = extract_pdf(path, tmp_path)

    assert document.file_path == "pdf/notes.pdf"


def test_missing_pdf(tmp_path):
    with pytest.raises(FileNotFoundError):
        extract_pdf(
            tmp_path / "missing.pdf",
            tmp_path
        )


def test_wrong_extension(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("Sample text")

    with pytest.raises(ValueError):
        extract_pdf(path, tmp_path)


def test_file_outside_root(tmp_path):
    selected = tmp_path / "selected"
    selected.mkdir()

    outside = tmp_path / "outside.pdf"
    create_pdf(outside, ["Private content"])

    with pytest.raises(ValueError):
        extract_pdf(outside, selected)


def create_docx(path, paragraphs):
    document = Document()

    for text in paragraphs:
        document.add_paragraph(text)

    document.save(path)


def test_docx_extraction(tmp_path):
    path = tmp_path / "notes.docx"
    document = Document()
    document.add_heading("Rental record", level=1)
    document.add_paragraph("வாடகை: Rs. 25000")
    document.save(path)

    extracted = extract_docx(path, tmp_path)

    assert extracted.file_name == "notes.docx"
    assert extracted.file_type == "docx"
    assert extracted.section_count == 2
    assert [section.text for section in extracted.sections] == [
        "Rental record", "வாடகை: Rs. 25000"
    ]
    assert all(section.location_type == "paragraph" for section in extracted.sections)


def test_docx_multiple_paragraphs(tmp_path):
    path = tmp_path / "notes.docx"
    create_docx(path, ["First", "Second", "Third"])

    document = extract_docx(path, tmp_path)

    assert [section.location_number for section in document.sections] == [1, 2, 3]
    assert [section.text for section in document.sections] == [
        "First", "Second", "Third"
    ]


def test_docx_empty_paragraph_preserves_number(tmp_path):
    path = tmp_path / "notes.docx"
    create_docx(path, ["First", "   ", "Third"])

    document = extract_docx(path, tmp_path)

    assert document.section_count == 2
    assert [section.location_number for section in document.sections] == [1, 3]
    assert document.sections[1].text == "Third"


def test_empty_docx(tmp_path):
    path = tmp_path / "empty.docx"
    create_docx(path, [])

    document = extract_docx(path, tmp_path)

    assert document.section_count == 0
    assert document.sections == []
    assert document.full_text == ""


def test_docx_relative_path(tmp_path):
    nested = tmp_path / "docx"
    nested.mkdir()
    path = nested / "notes.docx"
    create_docx(path, ["Sample text"])

    document = extract_docx(path, tmp_path)

    assert document.file_path == "docx/notes.docx"


def test_missing_docx(tmp_path):
    with pytest.raises(FileNotFoundError):
        extract_docx(tmp_path / "missing.docx", tmp_path)


def test_docx_wrong_extension(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("Sample text")

    with pytest.raises(ValueError):
        extract_docx(path, tmp_path)


def test_docx_file_outside_root(tmp_path):
    selected = tmp_path / "selected"
    selected.mkdir()
    outside = tmp_path / "outside.docx"
    create_docx(outside, ["Private content"])

    with pytest.raises(ValueError):
        extract_docx(outside, selected)


def test_txt_extraction(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("Python programming", encoding="utf-8")

    document = extract_txt(path, tmp_path)

    assert document.file_name == "notes.txt"
    assert document.file_type == "txt"
    assert document.section_count == 1
    assert document.sections[0].text == "Python programming"
    assert document.sections[0].location_type == "line"
    assert document.sections[0].location_number == 1


def test_txt_multiple_lines(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("First\nSecond\nThird", encoding="utf-8")

    document = extract_txt(path, tmp_path)

    assert [section.location_number for section in document.sections] == [1, 2, 3]
    assert [section.text for section in document.sections] == [
        "First", "Second", "Third"
    ]


def test_txt_empty_lines_preserve_numbers(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("First\n\n \t \nFourth", encoding="utf-8")

    document = extract_txt(path, tmp_path)

    assert document.section_count == 2
    assert [section.location_number for section in document.sections] == [1, 4]
    assert [section.text for section in document.sections] == ["First", "Fourth"]


def test_empty_txt(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("", encoding="utf-8")

    document = extract_txt(path, tmp_path)

    assert document.sections == []
    assert document.section_count == 0
    assert document.full_text == ""


def test_txt_tamil_unicode(tmp_path):
    path = tmp_path / "notes.txt"
    tamil_text = "\u0ba4\u0bae\u0bbf\u0bb4\u0bcd \u0b95\u0bb2\u0bcd\u0bb5\u0bbf"
    path.write_text(tamil_text, encoding="utf-8")

    document = extract_txt(path, tmp_path)

    assert document.sections[0].text == tamil_text


def test_txt_mixed_languages(tmp_path):
    path = tmp_path / "notes.txt"
    mixed_text = "Python \u0bae\u0bca\u0bb4\u0bbf"
    path.write_text(mixed_text, encoding="utf-8")

    document = extract_txt(path, tmp_path)

    assert document.sections[0].text == mixed_text


def test_txt_utf8_bom(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("First line", encoding="utf-8-sig")

    document = extract_txt(path, tmp_path)

    assert document.sections[0].text == "First line"

    invalid_path = tmp_path / "invalid.txt"
    invalid_path.write_bytes(b"\xff")

    with pytest.raises(UnicodeDecodeError):
        extract_txt(invalid_path, tmp_path)


def test_txt_windows_crlf(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_bytes(b"First\r\n\r\nThird\r\n")

    document = extract_txt(path, tmp_path)

    assert [section.location_number for section in document.sections] == [1, 3]
    assert [section.text for section in document.sections] == ["First", "Third"]


def test_txt_relative_path(tmp_path):
    nested = tmp_path / "txt"
    nested.mkdir()
    path = nested / "notes.txt"
    path.write_text("Sample text", encoding="utf-8")

    document = extract_txt(path, tmp_path)

    assert document.file_path == "txt/notes.txt"


def test_missing_txt(tmp_path):
    with pytest.raises(FileNotFoundError):
        extract_txt(tmp_path / "missing.txt", tmp_path)


def test_txt_wrong_extension(tmp_path):
    path = tmp_path / "notes.pdf"
    path.write_text("Sample text", encoding="utf-8")

    with pytest.raises(ValueError):
        extract_txt(path, tmp_path)


def test_txt_file_outside_root(tmp_path):
    selected = tmp_path / "selected"
    selected.mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_text("Private content", encoding="utf-8")

    with pytest.raises(ValueError):
        extract_txt(outside, selected)
