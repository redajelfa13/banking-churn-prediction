from scenario_engine.base_scenario import BaseScenario

import pandas as pd


class InactivityScenario(BaseScenario):
    """
    Scenario 1:
    Operational churn.

    Customer is considered churned if they were active
    during the observation window (months 1-6) and have
    zero transactions during the churn window (months 7-12).
    """

    @property
    def name(self):

        return "scenario_1"

    def evaluate(self, context):

        transactions = context.transactions.copy()

        transactions["tx_month"] = pd.to_numeric(
            transactions["tx_month"],
            errors="coerce",
        )

        activity = (
            transactions
            .assign(
                active=1
            )
            .groupby(
                [
                    "id_client",
                    "tx_month",
                ]
            )
            ["active"]
            .sum()
            .unstack(
                fill_value=0
            )
            .reindex(
                columns=range(1, 13),
                fill_value=0,
            )
        )

        observation_active = (
            activity.loc[:, 1:6]
            .sum(axis=1)
            > 0
        )

        churn_inactive = (
            activity.loc[:, 7:12]
            .sum(axis=1)
            == 0
        )

        result = (
            observation_active
            & churn_inactive
        ).astype(int).reset_index()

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