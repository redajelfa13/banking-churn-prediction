from scenario_engine.base_scenario import BaseScenario


class RelationshipWeakeningScenario(BaseScenario):
    """
    Scenario 2:
    Financial churn.

    Customer is considered churned if the average monthly
    ending balance decreases by more than 70% between the
    first three observed months and the last three observed months.
    """

    @property
    def name(self):
        return "scenario_2"

    def evaluate(self, context):

        accounts = context.accounts.copy()

        monthly_balance = (
            accounts
            .groupby(
                [
                    "id_client",
                    "annee",
                    "mois",
                ]
            )["encours_fin_periode"]
            .mean()
            .reset_index()
        )

        monthly_balance["period"] = (
            monthly_balance["annee"].astype(str)
            + "-"
            + monthly_balance["mois"].astype(str).str.zfill(2)
        )

        monthly_balance["period"] = (
            monthly_balance["period"]
            .astype("period[M]")
        )

        def calculate_drop(group):

            values = (
                group
                .sort_values("period")["encours_fin_periode"]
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

            return int(drop_ratio > 0.70)

        result = (
            monthly_balance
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