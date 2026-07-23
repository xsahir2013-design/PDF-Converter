from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import os


def export_excel(header, taxpayers, output_file):

    # Create folder if missing
    folder = os.path.dirname(output_file)

    if folder and not os.path.exists(folder):
        os.makedirs(folder)


    wb = Workbook()

    ws2 = wb.active
    ws2.title = "Taxpayers"


    headers = [
        "Sr",
        "RTO",
        "Status",
        "NTN/CNIC",
        "Business Name",
        "Address",
        "Payment Section",
        "Account Head",
        "Taxable Amount",
        "Tax Amount"
    ]


    ws2.append(headers)


    for taxpayer in taxpayers:
        
        # Split section into Payment Section and Account Head
        section_parts = taxpayer.section.split(" / ")
        payment_section = section_parts[0].strip() if len(section_parts) > 0 else taxpayer.section
        account_head = section_parts[1].strip() if len(section_parts) > 1 else ""

        ws2.append(
            [
                taxpayer.sr_no,
                taxpayer.tax_office.title(),
                taxpayer.status,
                taxpayer.cnic_ntn,
                taxpayer.name,
                taxpayer.address,
                payment_section,
                account_head,
                taxpayer.payment_amount,
                taxpayer.tax_deducted
            ]
        )


    for column in ws2.columns:
        max_length = 0
        letter = column[0].column_letter
        for cell in column:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws2.column_dimensions[letter].width = (max_length + 5)


    wb.save(output_file)

    print(
        f"Excel created: {output_file}"
    )