from dataclasses import dataclass, field
from typing import Literal


FileType = Literal["pdf", "docx", "txt"]
LocationType = Literal["page", "paragraph", "line"]


@dataclass
class DocumentSection:
    text: str
    location_type: LocationType
    location_number: int


@dataclass
class ExtractedDocument:
    file_path: str
    file_name: str
    file_type: FileType
    sections: list[DocumentSection] = field(
        default_factory=list
    )

    @property
    def full_text(self) -> str:
        return "\n\n".join(
            section.text for section in self.sections
        )

    @property
    def section_count(self) -> int:
        return len(self.sections)