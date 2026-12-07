from app.schemas import DocumentSection, ExtractedDocument


def test_document_section():
    section = DocumentSection(
        text="Laser properties",
        location_type="page",
        location_number=1
    )

    assert section.text == "Laser properties"
    assert section.location_type == "page"
    assert section.location_number == 1


def test_full_text():
    document = ExtractedDocument(
        file_path="pdf/physics.pdf",
        file_name="physics.pdf",
        file_type="pdf",
        sections=[
            DocumentSection("First page", "page", 1),
            DocumentSection("Second page", "page", 2)
        ]
    )

    assert document.full_text == "First page\n\nSecond page"


def test_section_count():
    document = ExtractedDocument(
        file_path="txt/notes.txt",
        file_name="notes.txt",
        file_type="txt",
        sections=[
            DocumentSection("First line", "line", 1),
            DocumentSection("Second line", "line", 2)
        ]
    )

    assert document.section_count == 2


def test_empty_document():
    document = ExtractedDocument(
        file_path="txt/empty.txt",
        file_name="empty.txt",
        file_type="txt"
    )

    assert document.full_text == ""
    assert document.section_count == 0


def test_independent_sections():
    doc1 = ExtractedDocument("a.txt", "a.txt", "txt")
    doc2 = ExtractedDocument("b.txt", "b.txt", "txt")

    doc1.sections.append(
        DocumentSection("Hello", "line", 1)
    )

    assert doc1.section_count == 1
    assert doc2.section_count == 0


def test_tamil_text():
    section = DocumentSection(
        text="தமிழ் மொழி",
        location_type="line",
        location_number=1
    )

    assert section.text == "தமிழ் மொழி"