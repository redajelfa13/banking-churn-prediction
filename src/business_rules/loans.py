import pandas as pd


class LoanRules:

    def __init__(
        self,
        loans: pd.DataFrame,
        clients: pd.DataFrame,
    ):
        self.loans = loans
        self.clients = clients

    def run(self) -> list[str]:

        results = []

        results.extend(
            self.check_loan_amount()
        )

        results.extend(
            self.check_schedule_consistency()
        )

        results.extend(
            self.check_default_consistency()
        )
        results.extend(
            self.check_balance_consistency()
        )

        return results

    def check_loan_amount(self) -> list[str]:

        results = []

        invalid_amount = self.loans[
            self.loans["montant_debloque"] <= 0
        ]

        results.append(
            f"Loan amount rule: "
            f"{len(invalid_amount)} invalid loan amounts"
        )

        return results

    def check_schedule_consistency(self) -> list[str]:

        invalid_schedule = self.loans[
            (
                self.loans["nb_echeances_cumul"] < 0
            )
            |
            (
                self.loans["nb_echeances_restant"] < 0
            )
            |
            (
                self.loans["nb_echeances_impayes"] < 0
            )
        ]

        return [
            f"Loan schedule rule: {len(invalid_schedule)} invalid schedules"
        ]
        

    def check_default_consistency(self) -> list[str]:

        invalid_default = self.loans[
            (
                self.loans["is_in_default"] == 1
            )
            &
            (
                (
                    self.loans["nb_echeances_impayes"] <= 0
                )
                |
                (
                    self.loans["cumul_impayes"] <= 0
                )
            )
        ]

        return [
            f"Loan default rule: {len(invalid_default)} inconsistent defaults"
        ]
    
    def check_balance_consistency(self) -> list[str]:

        invalid_balance = self.loans[
            (
                self.loans["mnt_encours"] < 0
            )
            |
            (
                self.loans["mnt_encours"] > self.loans["montant_debloque"]
            )
        ]

        return [
            f"Loan balance rule: {len(invalid_balance)} inconsistent outstanding balances"
        ]

        
