from pathlib import Path
import pandas as pd


class SplitDataLoader:
    """
    Loads datasets from train/validation/test split folders.
    """

    TABLES = [
        "clients",
        "details_comptes",
        "soldes",
        "transacions_clients",
        "transactions_monetique",
        "credits",
        "credits_avec_libelle",
        "pnb",
    ]

    def __init__(self, base_dir="outputs/split"):
        self.base_dir = Path(base_dir)

    def load_split(self, split_name: str) -> dict[str, pd.DataFrame]:
        split_dir = self.base_dir / split_name

        if not split_dir.exists():
            raise FileNotFoundError(
                f"Split folder not found: {split_dir}"
            )

        datasets = {}

        for table in self.TABLES:
            path = split_dir / f"{table}.csv"

            if not path.exists():
                raise FileNotFoundError(
                    f"Missing dataset: {path}"
                )

            datasets[table] = pd.read_csv(path)

        return datasets
