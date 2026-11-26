from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass
class Account:
    # Identifiers
    account_id: str
    customer_id: str
    product_code: str          # e.g. "COMPTE_COURANT", references products.yaml
    product_label: str         # human-readable label

    # Status
    is_primary: bool = True
    is_active: bool = True

    # Geography / ownership
    agency_id: str = ""
    currency: str = "MAD"

    # Dates
    opening_date: Optional[date] = None
    closing_date: Optional[date] = None

    # Balances (filled in by the engines later, not at account creation)
    initial_deposit_mad: float = 0.0

    # Product-specific terms (only relevant for DAT)
    term_months: Optional[int] = None
    interest_rate_annual: Optional[float] = None
