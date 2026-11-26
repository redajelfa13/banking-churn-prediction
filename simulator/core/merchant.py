from dataclasses import dataclass


@dataclass
class Merchant:
    """
    Represents a merchant (POS/ATM acceptance point).

    Used to generate realistic card transactions
    and maps to the transactions_monetique table.
    """

    merchant_id: str

    merchant_name: str

    merchant_acronym: str

    merchant_category: str

    mcc: str

    city: str

    country: str = "Morocco"

    terminal_id: str = ""

    risk_tier: str = "low"

    average_ticket: float = 0.0

    active: bool = True