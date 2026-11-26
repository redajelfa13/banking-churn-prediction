import pandas as pd


class TransactionRules:

    def __init__(
        self,
        transactions: pd.DataFrame,
        clients: pd.DataFrame,
    ):
        self.transactions = transactions
        self.clients = clients

    def run(self) -> list[str]:

        results = []

        results.extend(
            self.check_transaction_amount()
        )

        results.extend(
            self.check_transaction_direction()
        )

        results.extend(
            self.check_transaction_owner()
        )

        results.extend(
            self.check_transaction_date()
        )

        results.extend(
            self.check_transaction_currency()
        )

        return results

    def check_transaction_amount(
        self,
    ) -> list[str]:

        invalid_amount_count = (
            self.transactions["mon"] < 0
        ).sum()

        return [
            f"Transaction amount rule: "
            f"{invalid_amount_count} invalid amounts"
        ]

    def check_transaction_direction(
        self,
    ) -> list[str]:

        invalid_direction_count = (
            (
                (self.transactions["is_credit"] == 1)
                &
                (self.transactions["sens"] != "C")
            )
            |
            (
                (self.transactions["is_credit"] == 0)
                &
                (self.transactions["sens"] != "D")
            )
        ).sum()

        return [
            f"Transaction direction rule: "
            f"{invalid_direction_count} inconsistent directions"
        ]

    def check_transaction_owner(
        self,
    ) -> list[str]:

        client_ids = set(
            self.clients["id_client"]
        )

        orphan_count = (
            ~self.transactions["id_client"].isin(client_ids)
        ).sum()

        return [
            f"Transaction ownership rule: "
            f"{orphan_count} orphan transactions"
        ]

    def check_transaction_date(
        self,
    ) -> list[str]:

        transaction_dates = pd.to_datetime(
            self.transactions["dco"],
            errors="coerce",
        )

        future_count = (
            transaction_dates > pd.Timestamp("2025-12-31")
        ).sum()

        return [
            f"Transaction date rule: "
            f"{future_count} transactions with future dates"
        ]

    def check_transaction_currency(
        self,
    ) -> list[str]:

        invalid_currency_count = (
            self.transactions["id_devise"] != "MAD"
        ).sum()

        return [
            f"Transaction currency rule: "
            f"{invalid_currency_count} transactions with invalid currency"
        ]
