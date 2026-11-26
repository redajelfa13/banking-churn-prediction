from pathlib import Path

import pandas as pd

from scenario_engine.context import ScenarioContext
from scenario_engine.engine import ScenarioEngine
from scenario_engine.scenarios.inactivity_scenario import (
    InactivityScenario,
)
from scenario_engine.scenarios.relationship_weakening_scenario import (
    RelationshipWeakeningScenario,
)
from scenario_engine.scenarios.profitability_loss_scenario import (
    ProfitabilityLossScenario,
)


class ScenarioPipeline:

    def __init__(self):

        self.data_dir = Path("outputs/cleaned")

        self.splits = [
            "train",
            "validation",
            "test",
        ]

        self.scenarios = [
            InactivityScenario(),
            RelationshipWeakeningScenario(),
            ProfitabilityLossScenario(),
        ]

    def load_context(self, split):

        split_dir = self.data_dir / split

        return ScenarioContext(
            customers=pd.read_csv(split_dir / "clients.csv"),
            transactions=pd.read_csv(split_dir / "transacions_clients.csv"),
            accounts=pd.read_csv(split_dir / "details_comptes.csv"),
            loans=pd.read_csv(split_dir / "credits.csv"),
            pnb=pd.read_csv(split_dir / "pnb.csv"),
        )

    def process_split(self, split):

        print(f"Running scenarios for {split}...")

        context = self.load_context(split)

        labels = ScenarioEngine(
            self.scenarios
        ).run(context)
        context.customers = context.customers.drop(
            columns=[
                c for c in context.customers.columns
                if c.startswith("is_churn_")
            ],
            errors="ignore",
        )
        context.customers = context.customers.merge(
            labels,
            left_on="id_client",
            right_on="ID_CLIENT",
            how="left",
        ).drop(
            columns="ID_CLIENT"
        )

        output_file = (
            self.data_dir
            / split
            / "clients.csv"
        )

        context.customers.to_csv(
            output_file,
            index=False,
        )

        print(
            f"{split}: Updated {output_file}"
        )

    def run(self):

        for split in self.splits:
            self.process_split(split)

        print(
            "\nScenario engine completed."
        )


def main():

    ScenarioPipeline().run()


if __name__ == "__main__":
    main()
