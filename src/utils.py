import os
import re
from pathlib import Path
from typing import List


def clean_text(value: str) -> str:
    """Normalize whitespace in extracted text values."""
    return re.sub(r"\s+", " ", (value or "")).strip()


def is_pdf_file(path: str) -> bool:
    """Return True when the supplied path points to a PDF file."""
    return Path(path).suffix.lower() == ".pdf"


def list_pdf_files(folder: str) -> List[str]:
    """Return a sorted list of PDF files from a folder, including subfolders."""
    if not folder or not os.path.isdir(folder):
        return []

    pdf_files = []
    for root, _, files in os.walk(folder):
        for filename in files:
            if is_pdf_file(os.path.join(root, filename)):
                pdf_files.append(os.path.join(root, filename))
    return sorted(pdf_files)


def sanitize_filename(value: str) -> str:
    """Create a safe filename from a string value."""
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", value or "unknown")
    return safe[:80].strip("._") or "unknown"
