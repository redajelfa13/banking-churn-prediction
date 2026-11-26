from pathlib import Path

import numpy as np
import pandas as pd

from .config import DATA_DIR
from .schema import EXPECTED_TYPES


class DataLoader:

    def __init__(self):
        self.data_dir = Path(DATA_DIR)

    def load_table(
        self,
        table_name: str,
    ) -> pd.DataFrame:

        path = self.data_dir / f"{table_name}.csv"

        if not path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {path}"
            )

        df = pd.read_csv(path)
        df.columns = df.columns.str.lower()

        # Normalize string columns to ordinary Python-object strings.
        # This avoids ArrowStringArray boolean-indexing crashes
        # with the current pandas/pyarrow environment.
        for column in df.columns:
            if pd.api.types.is_string_dtype(df[column]):
                df[column] = df[column].astype(object)

        expected_types = EXPECTED_TYPES.get(
            table_name,
            {},
        )

        for column in df.columns:
            lower = column.lower()

            if lower == "id_date":
                continue

            if (
                lower.startswith("dt_")
                or lower.startswith("date")
                or lower.endswith("_date")
            ):
                expected_dtype = expected_types.get(
                    column
                )

                if (
                    expected_dtype is None
                    or not expected_dtype.startswith(
                        "datetime64["
                    )
                ):
                    continue

                unit = expected_dtype[
                    len("datetime64["):-1
                ]

                values = (
                    df[column]
                    .astype("string")
                    .replace(
                        {
                            "n": pd.NA,
                            "N": pd.NA,
                            "": pd.NA,
                            "nan": pd.NA,
                            "NaN": pd.NA,
                        }
                    )
                )

                valid = values.notna()

                converted = np.full(
                    len(values),
                    np.datetime64("NaT"),
                    dtype=f"datetime64[{unit}]",
                )

                if valid.any():
                    converted[
                        valid.to_numpy()
                    ] = (
                        values[valid]
                        .to_numpy(dtype=str)
                        .astype(
                            f"datetime64[{unit}]"
                        )
                    )

                df[column] = pd.Series(
                    converted,
                    index=df.index,
                )

        return df

    def load_tables(
        self,
        table_names: list[str],
    ) -> dict[str, pd.DataFrame]:

        return {
            table: self.load_table(table)
            for table in table_names
        }
