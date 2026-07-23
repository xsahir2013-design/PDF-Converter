import re

from src.models.taxpayer import Taxpayer


def clean_amount(value):
    if not value:
        return 0.0

    return float(
        value.replace(",", "").strip()
    )


def parse_taxpayers(text):

    taxpayers = []

    records = split_records(text)

    for record in records:

        sr_match = re.match(r"(\d+)", record)

        if not sr_match:
            continue

        sr_no = int(sr_match.group(1))


        cnic_match = re.search(
            r"\b\d{13}\b",
            record
        )

        cnic = cnic_match.group() if cnic_match else ""


        amounts = re.findall(
            r"\b\d{1,3}(?:,\d{3})+\b",
            record
        )


        payment = 0
        tax = 0

        if len(amounts) >= 2:
            payment = clean_amount(amounts[-2])
            tax = clean_amount(amounts[-1])


        section = ""

        section_match = re.search(
            r"(\d+[A-Z]+)\s*/\s*(B\d+)",
            record
        )

        if section_match:
            section = (
                section_match.group(1)
                + " / "
                + section_match.group(2)
            )


        taxpayers.append(
            Taxpayer(
                sr_no=sr_no,
                cnic_ntn=cnic,
                name=extract_name(record),
                tax_office=extract_tax_office(record),
                status=extract_status(record),
                section=section,
                payment_amount=payment,
                tax_deducted=tax,
                address=extract_address(record)
            )
        )


    return taxpayers



def split_records(text):

    lines = text.splitlines()

    records = []

    current = []

    for line in lines:

        line = line.strip()

        if re.match(r"^[1-9]\d?\s+RTO", line):

            if current:
                records.append(
                    "\n".join(current)
                )

            current = [line]

        else:

            if current:
                current.append(line)


    if current:
        records.append(
            "\n".join(current)
        )


    return records



def extract_name(record):
    lines = record.splitlines()
    name = []
    office = extract_tax_office(record)

    for line in lines:
        if re.search(r"\d{13}", line):
            break

        # Remove section and everything after it
        line = re.sub(r"\d+[A-Z]+\s*/\s*B\d+.*", "", line)

        # Remove SR NO, RTO, IND/
        line = re.sub(
            r"^\d+\s+RTO\s+([A-Z]+)/?",
            "",
            line,
            flags=re.I
        )

        # Remove tax office
        if office:
            line = re.sub(r"(?i)\b" + office + r"\b", "", line)

        # Clean up commas or amounts if left
        line = re.sub(
            r"\b\d{1,3}(?:,\d{3})+\b",
            "",
            line
        )

        if line.strip():
            name.append(line.strip())

    # join and replace multiple spaces with single space
    return re.sub(r"\s+", " ", " ".join(name)).strip()



def extract_tax_office(record):

    offices = [
        "MULTAN",
        "SARGODHA",
        "SAHIWAL",
        "BAHAWALPUR",
        "HYDERABAD",
        "FAISALABAD"
    ]

    for office in offices:

        if office in record.upper():

            return office

    return ""


def extract_status(record):
    match = re.search(r"^\d+\s+RTO\s+([A-Z]+)/?", record, flags=re.I | re.MULTILINE)
    if match:
        return match.group(1).upper()
    return "IND"


def extract_address(record):

    lines = record.splitlines()

    address = []

    found = False


    for line in lines:

        if re.search(r"\d{13}", line):

            found = True

            line = re.sub(
                r"\d{13}",
                "",
                line
            ).strip()


        if found:

            if re.search(
                r"\d+[A-Z]+\s*/\s*B\d+",
                line
            ):
                break


            if line:
                address.append(line.strip())


    return " ".join(address)