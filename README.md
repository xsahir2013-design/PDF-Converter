# CPR OCR Converter

A Windows desktop application for converting Pakistani FBR CPR PDF receipts into structured Excel data.

## Features
- Reads digital PDFs with pdfplumber
- Falls back to OCR for scanned PDFs with pytesseract + PyMuPDF
- Extracts CPR header and taxpayer rows
- Skips duplicate CPR numbers automatically
- Exports the final dataset to Excel with the required columns

## Requirements
Install Python dependencies:

```bash
pip install -r requirements.txt
```

For OCR to work, install Tesseract OCR and make sure its executable is on your PATH.

## Run the app

```bash
python -m src.main
```

Or directly:

```bash
python src/main.py
```

## Output columns
- CPR No
- Payment Date
- PSID
- NTN/CNIC
- Taxpayer Name
- Tax Office
- Payment Section
- Tax Type
- Tax Period
- Bank
- Amount
- Status
- PDF File Name