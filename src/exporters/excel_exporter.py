from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import os


def export_excel(header, taxpayers, output_file):

    # Create folder if missing
    folder = os.path.dirname(output_file)

    if folder and not os.path.exists(folder):
        os.makedirs(folder)


    wb = Workbook()


    # =========================
    # Sheet 1 - CPR Summary
    # =========================

    ws = wb.active
    ws.title = "CPR Summary"


    ws.append(["Field", "Value"])


    for key, value in header.items():

        ws.append(
            [
                key.replace("_", " ").title(),
                value
            ]
        )


    # =========================
    # Sheet 2 - Taxpayers
    # =========================

    ws2 = wb.create_sheet(
        "Taxpayers"
    )


    headers = [
        "Sr No",
        "CNIC / NTN",
        "Name",
        "Tax Office",
        "Section",
        "Payment Amount",
        "Tax Deducted",
        "Address"
    ]


    ws2.append(headers)


    for taxpayer in taxpayers:

        ws2.append(
            [
                taxpayer.sr_no,
                taxpayer.cnic_ntn,
                taxpayer.name,
                taxpayer.tax_office,
                taxpayer.section,
                taxpayer.payment_amount,
                taxpayer.tax_deducted,
                taxpayer.address
            ]
        )


    # Formatting

    for sheet in wb:

        for cell in sheet[1]:

            cell.font = Font(
                bold=True,
                color="FFFFFF"
            )

            cell.fill = PatternFill(
                "solid",
                fgColor="1F4E78"
            )

            cell.alignment = Alignment(
                horizontal="center"
            )


        for column in sheet.columns:

            max_length = 0

            letter = column[0].column_letter

            for cell in column:

                if cell.value:

                    max_length = max(
                        max_length,
                        len(str(cell.value))
                    )


            sheet.column_dimensions[letter].width = (
                max_length + 5
            )


    wb.save(output_file)

    print(
        f"Excel created: {output_file}"
    )