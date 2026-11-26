from pathlib import Path
import pandas as pd


class ChurnDataLoader:

    def __init__(self, base_path="outputs/features"):
        self.base_path = Path(base_path)

    def load_split(self, split):
        path = (
            self.base_path
            / split
            / "features.parquet"
        )

        if not path.exists():
            raise FileNotFoundError(
                f"Missing dataset: {path}"
            )

        return pd.read_parquet(path)

    def load_all(self):
        return {
            "train": self.load_split("train"),
            "validation": self.load_split("validation"),
            "test": self.load_split("test"),
        }
