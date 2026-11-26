from scenario_engine.base_scenario import BaseScenario


class ProfitabilityLossScenario(BaseScenario):
    """
    Scenario 3:
    Value churn.

    Customer is considered churned if the average monthly
    PNB decreases by more than 60% between the first three
    observed months and the last three observed months.
    """

    @property
    def name(self):
        return "scenario_3"

    def evaluate(self, context):

        pnb = context.pnb.copy()

        monthly_pnb = (
            pnb
            .groupby(
                [
                    "id_client",
                    "annee",
                    "mois",
                ]
            )["pnb_mois"]
            .mean()
            .reset_index()
        )

        monthly_pnb["period"] = (
            monthly_pnb["annee"].astype(str)
            + "-"
            + monthly_pnb["mois"].astype(str).str.zfill(2)
        )

        monthly_pnb["period"] = (
            monthly_pnb["period"]
            .astype("period[M]")
        )

        def calculate_drop(group):

            values = (
                group
                .sort_values("period")["pnb_mois"]
            )

            if len(values) < 6:
                return 0

            first_3 = values.head(3).mean()
            last_3 = values.tail(3).mean()

            if first_3 <= 0:
                return 0

            drop_ratio = (
                first_3 - last_3
            ) / first_3

            return int(drop_ratio > 0.60)

        result = (
            monthly_pnb
            .groupby("id_client")
            .apply(calculate_drop)
            .reset_index()
        )

        result.columns = [
            "ID_CLIENT",
            "is_churn",
        ]

        result["scenario"] = self.name

        return result[
            [
                "ID_CLIENT",
                "scenario",
                "is_churn",
            ]
        ]