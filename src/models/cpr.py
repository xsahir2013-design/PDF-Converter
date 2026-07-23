from dataclasses import dataclass
from typing import List
from .taxpayer import Taxpayer


@dataclass
class CPR:
    cpr_number: str
    payment_date: str
    section: str
    tax_year: str
    month_year: str
    rto: str
    ntn: str
    withholding_agent: str
    total_taxpayers: int
    total_payment: float
    total_tax: float
    taxpayers: List[Taxpayer]