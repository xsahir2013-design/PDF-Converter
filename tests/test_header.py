from src.parsers.taxpayer_parser import extract_taxpayers

with open(
    "samples/sample.txt",
    "r",
    encoding="utf-8"
) as f:

    text = f.read()

print(text)        # <-- Add this line

taxpayers = extract_taxpayers(text)

print("Total Taxpayers Found:", len(taxpayers))

for t in taxpayers[:5]:

    print("--------------------")
print("Sr:", t.sr_no)
print("CNIC:", t.cnic_ntn)
print("Name:", t.name)
print("Tax Office:", t.tax_office)
print("Section:", t.section)
print("Address:", t.address)
print("Payment:", t.payment_amount)
print("Tax:", t.tax_deducted)