# src/parsers/header_parser.py

import re


def clean_amount(value):
    """
    Convert comma separated amount into float.

    Example:
    94,414,409 -> 94414409.0
    """

    if not value:
        return 0.0

    try:
        return float(
            value.replace(",", "").strip()
        )
    except ValueError:
        return 0.0



def parse_header(text):
    """
    Extract CPR header information from FBR CPR PDF text.
    Returns dictionary.
    """

    data = {}


    patterns = {

        "cpr_number":
            r"CPR No\s*:\s*(IT-[0-9\-]+)",


        "payment_date":
            r"Payment Date\s*:\s*([0-9]{2}-[A-Za-z]{3}-[0-9]{4})",


        "payment_section":
            r"Payment Section\s*:\s*(.*?)RTO/LTO",


        "rto":
            r"RTO/LTO\s*:\s*([A-Z ]+)",


        "nature_of_payment":
            r"Nature of Payment\s*:\s*(.*?)Tax Year",


        "tax_year":
            r"Tax Year\s*:\s*(\d{4})",


        "account_head":
            r"Account Head\(NAM\)\s*:\s*([A-Z0-9]+)",


        "month_year":
            r"Month/Year\s*:\s*([0-9/]+)",


        "ntn":
            r"NTN / FTN\s*:\s*([A-Z0-9\-]+)",


        "registration_no":
            r"Registration / Inc No\.\s*:\s*([0-9]+)",


        "withholding_agent":
            r"Name\s*:\s*(.*?)\s*No\. of Tax Payers",


        "total_taxpayers":
            r"No\. of Tax Payers\s*:\s*(\d+)",


        "total":
            r"Total:\s*([\d,]+)\s+([\d,]+)",


        "amount_of_tax":
            r"Amount of Tax\s*:\s*([\d,]+)"

    }



    for key, pattern in patterns.items():

        match = re.search(
            pattern,
            text,
            flags=re.S | re.I
        )


        if not match:
            continue



        if key == "total":

            data["total_payment"] = clean_amount(
                match.group(1)
            )

            data["total_tax"] = clean_amount(
                match.group(2)
            )


        elif key == "amount_of_tax":

            data["total_tax"] = clean_amount(
                match.group(1)
            )


        else:

            data[key] = (
                match.group(1)
                .strip()
                .replace("\n", " ")
            )


    return data