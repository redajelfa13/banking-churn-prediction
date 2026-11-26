import pandas as pd


class ConsistencyChecker:

    REFERENCE_DATE = pd.Timestamp("2025-01-01")

    @staticmethod
    def check_clients(
        datasets: dict[str, pd.DataFrame],
    ) -> dict:

        clients = datasets["clients"].copy()

        age = (
            ConsistencyChecker.REFERENCE_DATE
            -
            clients["dt_naissance"]
        ).dt.days / 365.25

        relationship_years = (
            ConsistencyChecker.REFERENCE_DATE
            -
            clients["dt_ouverture"]
        ).dt.days / 365.25

        return {
            "age_under_18": int(
                (age < 18).sum()
            ),
            "negative_relationship_years": int(
                (relationship_years < 0).sum()
            ),
        }

    @staticmethod
    def check_loans(
        datasets: dict[str, pd.DataFrame],
    ) -> dict:

        loans = datasets["credits"]

        return {
            "loan_amount_less_or_equal_zero": int(
                (loans["montant_debloque"] <= 0).sum()
            ),
            "disbursement_after_first_installment": int(
                (
                    loans["date_deblocage"]
                    >
                    loans["date_premiere_echeance"]
                ).sum()
            ),
            "first_installment_after_last_installment": int(
                (
                    loans["date_premiere_echeance"]
                    >
                    loans["date_derniere_echeance"]
                ).sum()
            ),
        }
