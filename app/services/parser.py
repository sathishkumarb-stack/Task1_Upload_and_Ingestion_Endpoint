from pathlib import Path

import pymupdf
from docx import Document


def extract_text(file_path: str) -> str:
    """Extract text from PDF or DOCX files."""
    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".pdf":
        text_parts = []
        with pymupdf.open(file_path) as pdf:
            for page_number, page in enumerate(pdf, start=1):
                page_text = page.get_text()
                if page_text.strip():
                    text_parts.append(f"\n[Page {page_number}]\n{page_text}")
        return "\n".join(text_parts)

    if extension == ".docx":
        document = Document(file_path)
        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]
        return "\n".join(paragraphs)

    raise ValueError("Unsupported file type. Use PDF or DOCX.")
