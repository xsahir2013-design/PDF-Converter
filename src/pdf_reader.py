import os

import pdfplumber

from src.utils import clean_text


class PDFReader:
    """Reader for digital PDFs that contain selectable text."""

    def __init__(self, file_path: str):
        self.file_path = file_path

    def extract_text(self) -> str:
        if not os.path.exists(self.file_path):
            raise FileNotFoundError(f"PDF file not found: {self.file_path}")

        text_parts = []
        with pdfplumber.open(self.file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                if page_text:
                    text_parts.append(clean_text(page_text))
        return "\n".join(text_parts)


def extract_text_from_pdf(pdf_path: str) -> str:
    return PDFReader(pdf_path).extract_text()
