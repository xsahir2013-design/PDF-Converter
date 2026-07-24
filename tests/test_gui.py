from pathlib import Path

from src.gui import read_pdf


def test_read_pdf_falls_back_to_text_file(tmp_path: Path):
    pdf_path = tmp_path / "sample.pdf"
    pdf_path.write_bytes(b"not-a-real-pdf")

    text_path = tmp_path / "sample.txt"
    text_path.write_text("CPR No : IT-001\nPayment Date : 01-Jan-2026\nTaxpayer Name : Demo\n", encoding="utf-8")

    text = read_pdf(str(pdf_path))

    assert "CPR No" in text
    assert "Demo" in text
