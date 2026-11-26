from itertools import count
from pathlib import Path
import re
import pandas as pd


_customer_counter = count(1)
_account_counter = count(1)
_loan_counter = count(1)
_transaction_counter = count(1)
_terminal_counter = count(1)
_merchant_counter = count(1)


def _next_counter(value: int):
    return count(value + 1)


def _extract_max_id(path, column, prefix):
    file = Path(path)

    if not file.exists():
        return 0

    try:
        df = pd.read_csv(
            file,
            usecols=[column],
            dtype=str,
        )

        values = df[column].dropna()

        numbers = []

        for value in values:
            match = re.search(rf"{prefix}(\d+)", value)

            if match:
                numbers.append(int(match.group(1)))

        return max(numbers, default=0)

    except Exception:
        return 0


def initialize_id_counters(data_dir="data"):
    global _customer_counter
    global _account_counter
    global _transaction_counter

    customer_max = _extract_max_id(
        f"{data_dir}/clients.csv",
        "ID_CLIENT",
        "CLI",
    )

    account_max = _extract_max_id(
        f"{data_dir}/details_comptes.csv",
        "ID_COMPTE",
        "CPT",
    )

    transaction_max = _extract_max_id(
        f"{data_dir}/transacions_clients.csv",
        "TRANSACTION_ID",
        "TXN",
    )

    _customer_counter = _next_counter(customer_max)
    _account_counter = _next_counter(account_max)
    _transaction_counter = _next_counter(transaction_max)


def generate_customer_id():
    return f"CLI{next(_customer_counter):09d}"


def generate_account_id():
    return f"CPT{next(_account_counter):012d}"


def generate_loan_id():
    return f"CRD{next(_loan_counter):010d}"


def generate_transaction_id():
    return f"TXN{next(_transaction_counter):015d}"


def generate_terminal_id():
    return f"TERM{next(_terminal_counter):08d}"


def generate_merchant_id():
    return f"MER{next(_merchant_counter):08d}"
