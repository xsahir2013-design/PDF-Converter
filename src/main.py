import os
import sys

# Add the project root to sys.path to fix ModuleNotFoundError
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.pdf_reader import extract_text
from src.parsers.header_parser import parse_header
from src.parsers.taxpayer_parser import parse_taxpayers
from src.exporters.excel_exporter import export_excel


def main():

    pdf_file = "samples/cpr.pdf"

    output_file = "output/cpr_result.xlsx"


    # Extract PDF text
    text = extract_text(pdf_file)


    # Parse CPR header
    header = parse_header(text)


    # Parse taxpayers
    taxpayers = parse_taxpayers(text)


    # Export Excel
    export_excel(
        header,
        taxpayers,
        output_file
    )


    print("Completed successfully")


if __name__ == "__main__":
    main()