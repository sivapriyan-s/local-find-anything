from pathlib import Path
import textwrap

import pymupdf
from docx import Document


ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data" / "sample_corpus"

TOPICS = [
    (
        "python",
        "Python Programming",
        "Python functions, loops and exception handling.",
        "The coding assessment is scheduled for January 12.",
        "Practice list comprehensions and dictionary operations."
    ),
    (
        "physics",
        "Engineering Physics",
        "Laser light uses stimulated emission.",
        "The optics laboratory session starts at 10 AM.",
        "Revise interference, diffraction and laser properties."
    ),
    (
        "networking",
        "Computer Networking",
        "TCP provides reliable and ordered data delivery.",
        "The network maintenance window starts at 8 PM.",
        "Review IP addresses, DNS and network protocols."
    ),
    (
        "artificial_intelligence",
        "Artificial Intelligence",
        "Embeddings represent information as numerical vectors.",
        "The prototype review is planned for January 20.",
        "Compare keyword search and semantic similarity."
    ),
    (
        "cybersecurity",
        "Cybersecurity",
        "Multi-factor authentication reduces account takeover risk.",
        "The security audit is scheduled for February 8.",
        "Review account permissions and software updates."
    ),
    (
        "fitness",
        "Fitness Planning",
        "Progressive overload gradually increases training difficulty.",
        "The fictional training group meets on Mondays.",
        "Record weekly exercise progress and rest days."
    ),
    (
        "nutrition",
        "Nutrition Notes",
        "Protein contributes to muscle repair and growth.",
        "The fictional meal planning workshop starts at noon.",
        "Prepare balanced meals with varied food groups."
    ),
    (
        "rental",
        "Rental Agreement",
        "The fictional monthly rent is Rs. 8500.",
        "The fictional security deposit is Rs. 25000.",
        "Check the electricity meter before moving in."
    ),
    (
        "travel",
        "Chennai Travel",
        "The itinerary includes Marina Beach and Egmore Museum.",
        "The fictional group departure is at 7 AM.",
        "Carry water, tickets and a travel checklist."
    ),
    (
        "scholarship",
        "Student Scholarship",
        "The fictional scholarship provides Rs. 15000.",
        "The application deadline is March 15.",
        "Prepare academic records and an application letter."
    ),
    (
        "database",
        "Database Management",
        "SQLite stores structured data in a local database file.",
        "The database design review is on Friday.",
        "Practice SQL joins and database normalization."
    ),
    (
        "business",
        "Business Planning",
        "The fictional startup has a budget of Rs. 50000.",
        "The marketing meeting is scheduled for Tuesday.",
        "Prepare customer segments and operating cost estimates."
    ),
    (
        "resume",
        "Sample Resume",
        "The fictional candidate has Python and React skills.",
        "The mock interview is scheduled for February 12.",
        "Update the portfolio and project descriptions."
    ),
    (
        "agriculture",
        "Agriculture",
        "Drip irrigation supplies water near plant roots.",
        "The fictional farm inspection begins at 6 AM.",
        "Monitor soil moisture and crop health."
    ),
    (
        "renewable_energy",
        "Renewable Energy",
        "Solar panels convert sunlight into electrical energy.",
        "The fictional solar installation starts in April.",
        "Compare solar panel efficiency and maintenance costs."
    ),
]

TAMIL_NOTES = [
    ("education", "கல்வி", "மாணவர்களுக்கான மாதிரி தேர்வு ஜனவரி 18 அன்று நடைபெறும்."),
    ("technology", "தொழில்நுட்பம்", "செயற்கை நுண்ணறிவு கணினிகளுக்கு தகவல்களைப் புரிந்துகொள்ள உதவுகிறது."),
    ("travel", "பயணம்", "சென்னையில் மெரினா கடற்கரை ஒரு முக்கிய சுற்றுலாத் தலமாகும்."),
    ("agriculture", "விவசாயம்", "சொட்டு நீர்ப்பாசனம் மூலம் தண்ணீரைச் சேமிக்க முடியும்."),
    ("health", "உடல்நலம்", "தினசரி உடற்பயிற்சி உடல் ஆரோக்கியத்திற்கு உதவுகிறது."),
    ("food", "உணவு", "சீரான உணவில் புரதம் மற்றும் வைட்டமின்கள் அவசியம்."),
    ("environment", "சுற்றுச்சூழல்", "மரங்களை வளர்ப்பது சுற்றுச்சூழலைப் பாதுகாக்க உதவுகிறது."),
    ("transport", "போக்குவரத்து", "மாதிரி பேருந்து காலை எட்டு மணிக்குப் புறப்படும்."),
    ("library", "நூலகம்", "மாதிரி நூலகத்தில் புத்தகங்களை ஏழு நாட்கள் வைத்திருக்கலாம்."),
    ("energy", "ஆற்றல்", "சூரிய ஒளியிலிருந்து மின்சாரம் தயாரிக்க முடியும்."),
]

created = []


def prepare_path(relative_path):
    path = CORPUS / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists():
        raise FileExistsError(f"File already exists: {path}")

    return path


def save_pdf(relative_path, pages):
    path = prepare_path(relative_path)

    with pymupdf.open() as pdf:
        for content in pages:
            page = pdf.new_page()

            wrapped = "\n".join(
                textwrap.fill(line, width=85)
                for line in content.splitlines()
            )

            remaining = page.insert_textbox(
                pymupdf.Rect(50, 50, 545, 790),
                wrapped,
                fontsize=12
            )

            if remaining < 0:
                raise ValueError(f"PDF content overflow: {path}")

        pdf.save(str(path))

    created.append(relative_path)


def save_docx(relative_path, title, content):
    path = prepare_path(relative_path)

    document = Document()
    document.add_heading(title, level=1)
    document.add_paragraph(content)
    document.add_paragraph(
        "Synthetic sample document for search testing."
    )
    document.save(str(path))

    created.append(relative_path)


def save_txt(relative_path, content):
    path = prepare_path(relative_path)
    path.write_text(content, encoding="utf-8")

    created.append(relative_path)


def generate():
    existing = [
        p for p in CORPUS.rglob("*")
        if p.suffix.lower() in {".pdf", ".docx", ".txt"}
    ]

    if existing:
        raise RuntimeError(
            "Corpus already contains documents. "
            "Generation stopped to avoid overwriting data."
        )

    for slug, title, concept, event, task in TOPICS:

        save_pdf(
            f"pdf/{slug}_guide.pdf",
            [
                f"{title} - Reference Guide\n\n{concept}",
                f"{title} - Practical Activity\n\n{task}"
            ]
        )

        save_docx(
            f"docx/{slug}_record.docx",
            f"{title} - Planning Record",
            event
        )

        save_txt(
            f"txt/{slug}_checklist.txt",
            f"{title} - Checklist\n\n{task}"
        )

    save_pdf(
        "pdf/operating_systems.pdf",
        [
            "Operating Systems\n\nProcesses execute programs.",
            "Memory Management\n\nVirtual memory uses address translation.",
            "Scheduling\n\nRound robin assigns time slices."
        ]
    )

    save_pdf(
        "pdf/software_testing.pdf",
        [
            "Software Testing\n\nUnit tests verify individual functions.",
            "Integration tests verify component interactions.",
            "Regression testing checks existing functionality."
        ]
    )

    save_pdf(
        "pdf/sample_expense_report.pdf",
        [
            "Fictional Expense Report",
            "Equipment expenses: Rs. 12000.",
            "Software expenses: Rs. 3000.",
            "Total expenses: Rs. 15000."
        ]
    )

    # Long PDFs for testing page-level retrieval.
    inventory_pages = [
        (
            f"Inventory Record {i}\n\n"
            f"Item code: INV-{1000 + i}\n"
            f"Storage rack: {i}\n"
            f"Available quantity: {i * 3}\n"
            "All inventory records are fictional."
        )
        for i in range(1, 61)
    ]

    inventory_pages[41] += (
        "\nSpecial equipment: Portable thermal imaging camera."
    )

    save_pdf(
        "pdf/inventory_manual.pdf",
        inventory_pages
    )

    maintenance_pages = [
        (
            f"Maintenance Record {i}\n\n"
            f"Equipment identifier: EQ-{2000 + i}\n"
            f"Inspection interval: {i + 10} days\n"
            f"Maintenance batch: {i}\n"
            "All maintenance records are fictional."
        )
        for i in range(1, 56)
    ]

    maintenance_pages[36] += (
        "\nSpecial instruction: Replace the hydraulic pressure sensor."
    )

    save_pdf(
        "pdf/maintenance_manual.pdf",
        maintenance_pages
    )

    for slug, title, content in TAMIL_NOTES:
        save_txt(
            f"tamil/{slug}.txt",
            f"{title}\n\n{content}"
        )

    sources = [
        "# Dataset Sources",
        "",
        "All files below are AI-assisted synthetic sample documents.",
        "No real personal records or external documents were used.",
        "",
        "| File | Source | License status |",
        "| --- | --- | --- |"
    ]

    for name in sorted(created):
        sources.append(
            f"| {name} | Synthetic | No third-party source |"
        )

    (CORPUS / "SOURCES.md").write_text(
        "\n".join(sources),
        encoding="utf-8"
    )

    print("\nDataset generated successfully!")
    print(f"PDF: {sum(p.endswith('.pdf') for p in created)}")
    print(f"DOCX: {sum(p.endswith('.docx') for p in created)}")
    print(f"TXT: {sum(p.endswith('.txt') for p in created)}")
    print(f"Total: {len(created)} documents")


if __name__ == "__main__":
    generate()