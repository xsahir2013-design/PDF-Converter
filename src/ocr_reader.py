import os
from typing import Optional

import fitz
from PIL import Image
import pytesseract

from src.utils import clean_text


class OCRReader:
    """Fallback OCR reader for scanned PDFs using pytesseract and PyMuPDF."""

    def __init__(self, tesseract_cmd: Optional[str] = None):
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    def extract_text(self, pdf_path: str) -> str:
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        document = fitz.open(pdf_path)
        pages = []
        try:
            for page in document:
                try:
                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                except Exception:
                    continue
                image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                text = pytesseract.image_to_string(image, lang="eng")
                pages.append(text)
        finally:
            document.close()

        return "\n".join(clean_text(part) for part in pages if part)


def extract_text_from_scanned_pdf(pdf_path: str) -> str:
    return OCRReader().extract_text(pdf_path)
