import pandas as pd

from sklearn.model_selection import train_test_split


FEATURE_PATH = "outputs/features/features.parquet"


class FeatureLoader:

    def __init__(self, feature_path=FEATURE_PATH):

        self.feature_path = (
            f"outputs/features/{split}/features.parquet"
        )

        self.df = None
        self.X = None
        self.y = None

    def load(self):

        self.df = pd.read_parquet(self.feature_path)

        return self.df

    def get_features_target(self):

        self.X = self.df.drop(
            columns=["id_client", "target"]
        )

        self.y = self.df["target"]

        return self.X, self.y

    def split_data(
        self,
        test_size=0.2,
        random_state=42,
    ):

        return train_test_split(
            self.X,
            self.y,
            test_size=test_size,
            random_state=random_state,
            stratify=self.y,
        )
