from pathlib import Path

from src.extractor import deduplicate_records, parse_cpr_text


def test_parse_cpr_text_extracts_expected_fields():
    sample_text = Path("samples/sample.txt").read_text(encoding="utf-8")

    rows = parse_cpr_text(sample_text, source_name="sample.pdf")

    assert len(rows) > 0
    assert rows[0]["CPR No"].startswith("IT-20260411")
    assert rows[0]["NTN/CNIC"] == "3440217270865"
    assert rows[0]["Amount"] == 3482587.0
    assert rows[0]["Tax Type"].startswith("Withheld")


def test_deduplicate_records_skips_duplicate_cpr_numbers():
    rows = [
        {"CPR No": "IT-001", "NTN/CNIC": "111", "Amount": 100.0},
        {"CPR No": "IT-001", "NTN/CNIC": "222", "Amount": 200.0},
        {"CPR No": "IT-002", "NTN/CNIC": "333", "Amount": 300.0},
    ]

    deduped = deduplicate_records(rows)

    assert len(deduped) == 2
    assert [row["CPR No"] for row in deduped] == ["IT-001", "IT-002"]
