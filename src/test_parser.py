import sys
import pdfplumber


def extract_pdf_text(pdf_path):
    """Extract all text from a PDF."""
    all_text = []

    with pdfplumber.open(pdf_path) as pdf:
        print(f"Total Pages: {len(pdf.pages)}")

        for page_number, page in enumerate(pdf.pages, start=1):
            print(f"Reading Page {page_number}...")

            text = page.extract_text()

            if text:
                all_text.append(text)
            else:
                all_text.append(f"[No text found on page {page_number}]")

    return "\n\n".join(all_text)


def main():
    if len(sys.argv) != 2:
        print("Usage:")
        print("python3 test_parser.py yourfile.pdf")
        return

    pdf_path = sys.argv[1]

    print("\nOpening PDF...\n")

    try:
        text = extract_pdf_text(pdf_path)

        print("=" * 80)
        print(text)
        print("=" * 80)

        with open("output/raw_text.txt", "w", encoding="utf-8") as f:
            f.write(text)

        print("\n✅ Text saved to output/raw_text.txt")

    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()