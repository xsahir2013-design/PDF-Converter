import re
from typing import Dict, Optional


def parse_header(text: str) -> Dict[str, str]:
    """
    Parse header information from text using regex patterns.
    
    Args:
        text: The input text to parse
        
    Returns:
        Dictionary containing extracted data with empty strings as defaults
    """
    data = {}

    patterns = {
        "cpr_no": r"CPR\s+No\s*:\s*([^\n]+?)(?:\n|$)",
        "payment_date": r"Payment\s+Date\s*:\s*([^\n]+?)(?:\n|$)",
        "payment_section": r"Payment\s+Section\s*:\s*([^\n]+?)(?:\n|$)",
        "tax_year": r"Tax\s+Year\s*:\s*([^\n]+?)(?:\n|$)",
        "account_head": r"Account\s+Head\s*(?:NAM)?\s*:\s*([^\n]+?)(?:\n|$)",
        "month_year": r"Month\s*/\s*Year\s*:\s*([^\n]+?)(?:\n|$)",
        "ntn": r"NTN\s*/\s*FTN\s*:\s*([^\n]+?)(?:\n|$)",
        "registration_no": r"Registration\s*/\s*Inc\s+No\.\s*:\s*([^\n]+?)(?:\n|$)",
        "withholding_agent": r"Name\s*:\s*([^\n]+?)(?:\n|$)",
        "tax_payers": r"No\.\s*of\s*Tax\s+Payers\s*:\s*(\d+)",
        "amount_tax": r"Amount\s+of\s+Tax\s*:\s*([\d,]+)"
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, text, re.MULTILINE | re.IGNORECASE)
        if match:
            value = match.group(1).strip()
            # Remove extra whitespace
            data[key] = re.sub(r'\s+', ' ', value)
        else:
            data[key] = ""

    # Extract total payment and tax
    total_match = re.search(r"Total\s*:\s*([\d,]+)\s+([\d,]+)", text, re.IGNORECASE)
    if total_match:
        data["total_payment"] = total_match.group(1).strip()
        data["total_tax"] = total_match.group(2).strip()
    else:
        data["total_payment"] = ""
        data["total_tax"] = ""

    # Extract tax office
    office_match = re.search(r"RTO\s+([A-Z\s]+?)(?:\n|$)", text, re.MULTILINE)
    data["tax_office"] = office_match.group(1).strip() if office_match else ""

    return data