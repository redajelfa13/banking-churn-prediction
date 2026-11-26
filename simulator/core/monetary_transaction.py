from dataclasses import dataclass
from datetime import datetime


@dataclass
class MonetaryTransaction:
    """
    Represents a card (POS/ATM) transaction.

    Maps directly to the
    transactions_monetique table.
    """

    customer_id: str

    micro_ref_number: str

    terminal_id: str

    merchant_name: str

    merchant_city: str

    merchant_country: str

    mcc: str

    processing_code: str

    origin_code: str

    transaction_code: str

    transaction_date: datetime

    billing_amount_mad: float