from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Transaction:
    """
    Represents a generic banking transaction.
    Maps to the transacions_clients SQL table, extended with
    merchant-level detail for segmentation/behavioral features.
    """

    transaction_id: str
    customer_id: str
    account_id: str
    agency_id: str
    currency: str

    booking_date: date
    value_date: date
    date_id: int

    amount: float
    direction: str
    operation: str

    merchant_category: Optional[str] = None
    merchant_label: Optional[str] = None
    merchant_acronym: Optional[str] = None
    merchant_city: Optional[str] = None
    merchant_country: Optional[str] = None
    merchant_mcc: Optional[str] = None

    status: str = "BOOKED"
