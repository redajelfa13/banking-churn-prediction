from ..common.loader import ChurnDataLoader

from .config import TARGET


class Scenario1Loader(ChurnDataLoader):

    DROP_COLUMNS = [
        "id_client",
        "target",
        "is_churn",
        "is_churn_scenario_1",
        "is_churn_scenario_2",
        "is_churn_scenario_3",
        "is_churn_inactivity_3_months",
        "is_churn_relationship_weakening_balance_drop",
        "is_churn_profitability_loss_pnb_drop",
        
    ]

    def prepare_split(self, split):

        df = self.load_split(split)

        y = df[TARGET]

        x = df.drop(
            columns=self.DROP_COLUMNS,
            errors="ignore",
        )

        return {
            "x": x,
            "y": y,
        }

    def load_datasets(self):

        return {
            "train": self.prepare_split("train"),
            "validation": self.prepare_split("validation"),
            "test": self.prepare_split("test"),
        }