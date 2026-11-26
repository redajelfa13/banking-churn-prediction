from pathlib import Path
import gc

import pandas as pd

from .accounts import AccountRules
from .clients import ClientRules
from .loans import LoanRules
from .transactions import TransactionRules
from .pnb import PnbRules


class BusinessRulesEngine:

    def __init__(self):

        self.data_dir = Path(
            "outputs/cleaned"
        )

        self.splits = [
            "train",
            "validation",
            "test",
        ]

        self.results = {}

        self.transaction_chunk_size = 250_000

    def load_clients(
        self,
        split: str,
    ) -> pd.DataFrame:

        return pd.read_csv(
            self.data_dir / split / "clients.csv"
        )

    def run_clients(
        self,
        clients: pd.DataFrame,
    ) -> list[str]:

        return ClientRules(
            clients
        ).run()

    def run_accounts(
        self,
        split: str,
        clients: pd.DataFrame,
    ) -> list[str]:

        accounts = pd.read_csv(
            self.data_dir / split / "details_comptes.csv"
        )

        try:
            return AccountRules(
                accounts,
                clients,
            ).run()
        finally:
            del accounts
            gc.collect()

    def run_loans(
        self,
        split: str,
        clients: pd.DataFrame,
    ) -> list[str]:

        loans = pd.read_csv(
            self.data_dir / split / "credits.csv"
        )

        try:
            return LoanRules(
                loans,
                clients,
            ).run()
        finally:
            del loans
            gc.collect()

    def run_transactions(
        self,
        split: str,
        clients: pd.DataFrame,
    ) -> list[str]:

        transaction_path = (
            self.data_dir
            / split
            / "transacions_clients.csv"
        )

        results = []

        for transactions in pd.read_csv(
            transaction_path,
            chunksize=self.transaction_chunk_size,
        ):

            chunk_results = TransactionRules(
                transactions,
                clients,
            ).run()

            results.extend(
                chunk_results
            )

            del transactions
            gc.collect()

        return results

    def run_pnb(
        self,
        split: str,
        clients: pd.DataFrame,
    ) -> list[str]:

        pnb = pd.read_csv(
            self.data_dir / split / "pnb.csv"
        )

        try:
            return PnbRules(
                pnb,
                clients,
            ).run()
        finally:
            del pnb
            gc.collect()

    def process_split(
        self,
        split: str,
    ) -> list[str]:

        clients = self.load_clients(
            split
        )

        try:
            results = []

            results.extend(
                self.run_clients(
                    clients
                )
            )

            results.extend(
                self.run_accounts(
                    split,
                    clients,
                )
            )

            results.extend(
                self.run_loans(
                    split,
                    clients,
                )
            )

            results.extend(
                self.run_transactions(
                    split,
                    clients,
                )
            )

            results.extend(
                self.run_pnb(
                    split,
                    clients,
                )
            )

            return results

        finally:
            del clients
            gc.collect()

    def run(self) -> dict[str, list[str]]:

        for split in self.splits:

            self.results[split] = (
                self.process_split(
                    split
                )
            )

        return self.results
