import pandas as pd

from .constants import TARGET_COLUMNS, TARGET


class ChurnPreprocessor:

    def __init__(self):

        self.target = TARGET

    def prepare(self, df: pd.DataFrame):

        data = df.copy()

        y = data[self.target].copy()

        columns_to_drop = [
            col
            for col in TARGET_COLUMNS
            if col in data.columns
        ]

        X = data.drop(
            columns=columns_to_drop,
            errors="ignore",
        )

        return X, y
