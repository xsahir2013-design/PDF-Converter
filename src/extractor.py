import re
from typing import Dict, List

from src.utils import clean_text


def parse_cpr_text(text: str, source_name: str) -> List[Dict[str, object]]:
    """Parse CPR text into a list of normalized row dictionaries."""
    rows: List[Dict[str, object]] = []
    header = parse_header_fields(text)
    taxpayer_blocks = split_taxpayer_blocks(text)

    for block in taxpayer_blocks:
        record = parse_taxpayer_block(block)
        if not record:
            continue

        row = {
            "CPR No": header.get("cpr_no", ""),
            "Payment Date": header.get("payment_date", ""),
            "PSID": header.get("psid", ""),
            "NTN/CNIC": record.get("cnic_ntn", ""),
            "Taxpayer Name": record.get("name", ""),
            "Tax Office": record.get("tax_office", ""),
            "Payment Section": record.get("section", ""),
            "Tax Type": header.get("tax_type", ""),
            "Tax Period": header.get("tax_period", ""),
            "Bank": header.get("bank", ""),
            "Amount": record.get("payment_amount", 0.0),
            "Status": record.get("status", ""),
            "PDF File Name": source_name,
        }
        rows.append(row)

    return rows


def parse_header_fields(text: str) -> Dict[str, str]:
    """Extract the CPR header metadata from text."""
    data: Dict[str, str] = {}

    patterns = {
        "cpr_no": r"CPR\s+No\s*:\s*([^\n]+)",
        "payment_date": r"Payment\s+Date\s*:\s*([^\n]+)",
        "psid": r"PSID\s*:\s*([^\n]+)",
        "tax_type": r"Nature\s+of\s+Payment\s*:\s*([^\n]+)",
        "tax_period": r"Month/Year\s*:\s*([^\n]+)",
        "bank": r"Bank\s*&\s*Branch\s*:\s*([^\n]+)",
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            data[key] = clean_text(match.group(1))
        else:
            data[key] = ""

    return data


def split_taxpayer_blocks(text: str) -> List[str]:
    """Split the text into discrete taxpayer records."""
    blocks: List[str] = []
    current: List[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if re.match(r"^\d+\s+RTO", stripped, re.IGNORECASE):
            if current:
                blocks.append("\n".join(current))
            current = [stripped]
        elif current:
            current.append(stripped)
    if current:
        blocks.append("\n".join(current))
    return blocks


def parse_taxpayer_block(block: str) -> Dict[str, object]:
    """Build a single taxpayer record from one block of OCR or text data."""
    if not block:
        return {}

    cnic_match = re.search(r"\b\d{13}\b", block)
    cnic_ntn = cnic_match.group(0) if cnic_match else ""

    name = extract_name(block)
    section = extract_section(block)
    status = extract_status(block)
    payment_amount = extract_amount(block)

    return {
        "cnic_ntn": cnic_ntn,
        "name": name,
        "section": section,
        "status": status,
        "payment_amount": payment_amount,
        "tax_office": extract_tax_office(block),
    }


def extract_name(block: str) -> str:
    lines = [line.strip() for line in block.splitlines() if line.strip()]
    filtered = []
    for line in lines:
        if re.search(r"\b\d{13}\b", line):
            break
        line = re.sub(r"\d+[A-Z]+\s*/\s*B\d+.*", "", line, flags=re.IGNORECASE)
        line = re.sub(r"^\d+\s+RTO\s+[A-Z/]+", "", line, flags=re.IGNORECASE)
        if line:
            filtered.append(line)
    return clean_text(" ".join(filtered))


def extract_section(block: str) -> str:
    match = re.search(r"(\d+[A-Z]+)\s*/\s*(B\d+)", block, flags=re.IGNORECASE)
    return f"{match.group(1)} / {match.group(2)}" if match else ""


def extract_status(block: str) -> str:
    match = re.search(r"^\d+\s+RTO\s+([A-Z/]+)", block, flags=re.IGNORECASE | re.MULTILINE)
    return match.group(1).upper() if match else ""


def extract_tax_office(block: str) -> str:
    offices = ["MULTAN", "SARGODHA", "Sahiwal", "BAHAWALPUR", "HYDERABAD", "FAISALABAD"]
    upper_block = block.upper()
    for office in offices:
        if office.upper() in upper_block:
            return office.upper()
    return ""


def extract_amount(block: str) -> float:
    amounts = re.findall(r"\b\d{1,3}(?:,\d{3})+\b", block)
    if len(amounts) >= 2:
        return float(amounts[-2].replace(",", ""))
    return 0.0


def deduplicate_records(rows: List[Dict[str, object]]) -> List[Dict[str, object]]:
    """Keep the first occurrence of each CPR number and remove duplicates."""
    deduped: List[Dict[str, object]] = []
    seen = set()
    for row in rows:
        cpr_number = str(row.get("CPR No", "")).strip()
        if cpr_number in seen:
            continue
        seen.add(cpr_number)
        deduped.append(row)
    return deduped
