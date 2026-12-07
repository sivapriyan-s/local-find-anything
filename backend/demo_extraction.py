from pathlib import Path

from app.extractors import extract_docx, extract_pdf, extract_txt


ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "sample_corpus"

document = extract_pdf(
    CORPUS / "pdf" / "inventory_manual.pdf",
    CORPUS
)

print("=== PDF EXTRACTION ===")
print(f"File: {document.file_name}")
print(f"Path: {document.file_path}")
print(f"Type: {document.file_type}")
print(f"Extracted sections: {document.section_count}")

for section in document.sections:
    if section.location_number == 42:
        print("\n=== PAGE 42 ===")
        print(section.text)


document = extract_docx(
    CORPUS / "docx" / "rental_record.docx",
    CORPUS
)

print("\n=== DOCX EXTRACTION ===")
print(f"File: {document.file_name}")
print(f"Path: {document.file_path}")
print(f"Type: {document.file_type}")
print(f"Extracted sections: {document.section_count}")

for section in document.sections:
    print(f"Paragraph {section.location_number}: {section.text}")


for relative_path in (
    "txt/python_checklist.txt",
    "tamil/education.txt"
):
    document = extract_txt(CORPUS / relative_path, CORPUS)

    print("\n=== TXT EXTRACTION ===")
    print(f"File: {document.file_name}")
    print(f"Path: {document.file_path}")
    print(f"Type: {document.file_type}")
    print(f"Extracted sections: {document.section_count}")

    for section in document.sections:
        print(f"Line {section.location_number}: {section.text}")
