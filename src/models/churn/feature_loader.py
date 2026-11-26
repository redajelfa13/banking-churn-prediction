import pandas as pd


class FeatureLoader:

    def __init__(self, split="train"):
        self.feature_path = (
            f"outputs/features/{split}/features.parquet"
        )

    def load(self):

        df = pd.read_parquet(self.feature_path)

        X = df.drop(
            columns=["id_client", "target"]
        )

        y = df["target"]

        return X, y