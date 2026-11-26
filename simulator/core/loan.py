from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Loan:
    # -------------------------
    # Identifiers
    # -------------------------
    loan_id: str
    customer_id: str
    loan_type: str

    # -------------------------
    # Financial information
    # -------------------------
    amount_disbursed_mad: float
    monthly_payment_mad: float
    interest_rate_annual: float

    # -------------------------
    # Duration
    # -------------------------
    duration_months: int
    n_installments_total: int
    n_installments_remaining: int = 0
    n_installments_unpaid: int = 0

    # -------------------------
    # Status
    # -------------------------
    is_active: bool = True
    is_in_default: bool = False
    cumulative_unpaid_mad: float = 0.0

    # -------------------------
    # Dates
    # -------------------------
    disbursement_date: Optional[date] = None
    first_installment_date: Optional[date] = None
    last_installment_date: Optional[date] = None

    # -------------------------
    # Agency
    # -------------------------
    agency_id: str = ""