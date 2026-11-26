import pandas as pd


class PnbRules:

    def __init__(
        self,
        pnb: pd.DataFrame,
        clients: pd.DataFrame,
    ):
        self.pnb = pnb
        self.clients = clients

    def run(self) -> list[str]:

        results = []

        results.extend(
            self.check_monthly_pnb()
        )

        results.extend(
            self.check_cumulative_pnb()
        )

        results.extend(
            self.check_pnb_owner()
        )
        results.extend(
            self.check_pnb_values()
        )

        return results

    def check_monthly_pnb(
        self,
    ) -> list[str]:

        results = []

        invalid_monthly = self.pnb[
            self.pnb["pnb_mois"] < 0
        ]

        results.append(
            f"Monthly PNB rule: "
            f"{len(invalid_monthly)} invalid monthly PNB values"
        )

        return results

    def check_cumulative_pnb(self) -> list[str]:

        invalid_cumulative = self.pnb[
            (
                self.pnb["pnb_cum"] < 0
            )
            |
            (
                self.pnb["pnb_cum"].isna()
            )
        ]

        return [
            f"Cumulative PNB rule: {len(invalid_cumulative)} invalid cumulative PNB values"
        ]

    def check_pnb_owner(
        self,
    ) -> list[str]:

        results = []

        client_ids = set(
            self.clients["id_client"]
        )

        orphan_pnb = self.pnb[
            ~self.pnb["id_client"].isin(
                client_ids
            )
        ]

        results.append(
            f"PNB ownership rule: "
            f"{len(orphan_pnb)} orphan PNB records"
        )

        return results
    def check_pnb_values(self) -> list[str]:

        invalid_values = self.pnb[
            (
                self.pnb["pnb_mois"].isna()
            )
            |
            (
                self.pnb["pnb_cum"].isna()
            )
        ]

        return [
            f"PNB value rule: {len(invalid_values)} records with missing PNB values"
        ]
