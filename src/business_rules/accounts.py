import pandas as pd


class AccountRules:

    def __init__(
        self,
        accounts: pd.DataFrame,
        clients: pd.DataFrame,
    ):
        self.accounts = accounts
        self.clients = clients

    def run(self) -> list[str]:

        results = []

        results.extend(
            self.check_account_owner()
        )

        results.extend(
            self.check_overdraft_consistency()
        )

        results.extend(
            self.check_closed_account_consistency()
        )
        results.extend(
            self.check_currency_consistency()
        )
        results.extend(
            self.check_opening_date_consistency()
        )

        return results
        

    def check_account_owner(self) -> list[str]:

        results = []

        client_ids = set(
            self.clients["id_client"]
        )

        orphan_accounts = self.accounts[
            ~self.accounts["id_client"].isin(
                client_ids
            )
        ]

        results.append(
            f"Account ownership rule: "
            f"{len(orphan_accounts)} orphan accounts found"
        )

        return results

    def check_overdraft_consistency(self) -> list[str]:

        results = []

        invalid_overdraft = self.accounts[
            (
                self.accounts["has_overdraft"] == 1
            )
            &
            (
                self.accounts["encours_fin_periode"] >= 0
            )
        ]

        results.append(
            f"Overdraft consistency rule: "
            f"{len(invalid_overdraft)} inconsistent overdraft accounts"
        )
        return results
    def check_closed_account_consistency(self) -> list[str]:

        invalid_closed = self.accounts[
            (
                self.accounts["is_closed"] == 1
            )
            &
            (
                self.accounts["fl_ferm_cpt"] != "Y"
            )
        ]

        return [
            f"Closed account consistency rule: {len(invalid_closed)} inconsistent closed accounts"
        ]
        
    def check_currency_consistency(self) -> list[str]:

        invalid_currency = self.accounts[
            self.accounts["devise_compte"] != "MAD"
        ]

        return [
            f"Account currency rule: {len(invalid_currency)} accounts with invalid currency"
        ]
    
    def check_opening_date_consistency(self) -> list[str]:

        opening_dates = pd.to_datetime(
            self.accounts["dt_ouv_cpt"],
            errors="coerce",
        )

        snapshot_dates = pd.to_datetime(
            {
                "year": self.accounts["annee"],
                "month": self.accounts["mois"],
                "day": 1,
            }
        ) + pd.offsets.MonthEnd(0)

        invalid_dates = self.accounts[
            opening_dates > snapshot_dates
        ]

        return [
            f"Account opening date rule: {len(invalid_dates)} accounts opened after reference date"
        ]
    
        
