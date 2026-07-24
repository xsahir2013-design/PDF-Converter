from dataclasses import dataclass


@dataclass
class Taxpayer:

    sr_no: int

    cnic_ntn: str

    name: str

    tax_office: str

    status: str

    section: str

    payment_amount: float

    tax_deducted: float

    address: str


    def to_dict(self):
        return {
            "Sr No": self.sr_no,
            "CNIC/NTN": self.cnic_ntn,
            "Name": self.name,
            "Tax Office": self.tax_office,
            "Section": self.section,
            "Payment Amount": self.payment_amount,
            "Tax Deducted": self.tax_deducted,
            "Address": self.address
        }