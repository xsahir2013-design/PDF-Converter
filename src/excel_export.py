import os
from typing import List, Dict

import pandas as pd


def export_excel(rows: List[Dict[str, object]], output_path: str) -> str:
    """Export CPR rows to an Excel workbook with the required columns."""
    columns = [
        "CPR No",
        "Payment Date",
        "PSID",
        "NTN/CNIC",
        "Taxpayer Name",
        "Tax Office",
        "Payment Section",
        "Tax Type",
        "Tax Period",
        "Bank",
        "Amount",
        "Status",
        "PDF File Name",
    ]

    folder = os.path.dirname(output_path)
    if folder and not os.path.exists(folder):
        os.makedirs(folder, exist_ok=True)

    df = pd.DataFrame(rows, columns=columns)
    df.to_excel(output_path, index=False, engine="openpyxl")
    return output_path
