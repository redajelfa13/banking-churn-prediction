import pandas as pd


class ScenarioEngine:
    """
    Executes churn definition scenarios.
    """

    def __init__(self, scenarios):
        self.scenarios = scenarios

    def run(self, context):
        """
        Run all scenarios on the dataset.

        Returns:
            DataFrame containing one row per customer and one
            column per churn scenario.
        """

        results = []

        for scenario in self.scenarios:
            results.append(
                scenario.evaluate(
                    context
                )
            )

        return (
            pd.concat(
                results,
                ignore_index=True,
            )
            .pivot(
                index="ID_CLIENT",
                columns="scenario",
                values="is_churn",
            )
            .add_prefix("is_churn_")
            .reset_index()
            .rename_axis(None, axis=1)
        )
