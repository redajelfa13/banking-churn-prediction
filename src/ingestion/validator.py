import pandas as pd

from .schema import (
    PRIMARY_KEYS,
    FOREIGN_KEYS,
    EXPECTED_COLUMNS,
    EXPECTED_TYPES,
)


class DataValidator:

    @staticmethod
    def validate_not_empty(
        table_name: str,
        df: pd.DataFrame,
    ) -> None:

        if df.empty:
            raise ValueError(
                f"{table_name} is empty."
            )

    @classmethod
    def validate_columns(
        cls,
        table_name: str,
        df: pd.DataFrame,
    ) -> None:

        actual = set(df.columns)
        expected = set(EXPECTED_COLUMNS[table_name])

        missing = expected - actual
        extra = actual - expected

        if missing:
            raise ValueError(
                f"{table_name}: missing columns: {sorted(missing)}"
            )

        if extra:
            raise ValueError(
                f"{table_name}: unexpected columns: {sorted(extra)}"
            )

    @staticmethod
    def validate_primary_key_nulls(
        table_name: str,
        df: pd.DataFrame,
    ) -> None:

        if table_name not in PRIMARY_KEYS:
            return

        pk = PRIMARY_KEYS[table_name]

        if df[pk].isnull().any().any():
            raise ValueError(
                f"{table_name}: NULL values found in primary key."
            )

    @staticmethod
    def validate_primary_key(
        table_name: str,
        df: pd.DataFrame,
    ) -> None:

        if table_name not in PRIMARY_KEYS:
            return

        pk = PRIMARY_KEYS[table_name]

        duplicates = df.duplicated(subset=pk).sum()

        if duplicates > 0:
            if table_name in {"credits", "credits_avec_libelle"}:
                print(
                    f"WARNING: {table_name}: found "
                    f"{duplicates} duplicate primary keys. "
                    f"Continuing pipeline."
                )
                return

            raise ValueError(
                f"{table_name}: found {duplicates} duplicate primary keys."
            )

    @staticmethod
    def validate_foreign_keys(
        table_name: str,
        df: pd.DataFrame,
        datasets: dict[str, pd.DataFrame],
    ) -> None:

        if table_name not in FOREIGN_KEYS:
            return

        for column, ref_table, ref_column in FOREIGN_KEYS[table_name]:

            reference_df = datasets[ref_table]

            missing = (
                ~df[column].isin(reference_df[ref_column])
            ).sum()

            if missing > 0:
                raise ValueError(
                    f"{table_name}: {missing} foreign key violations "
                    f"on {column} -> {ref_table}.{ref_column}"
                )

    @classmethod
    def validate_data_types(
        cls,
        table_name: str,
        df: pd.DataFrame,
    ) -> None:

        expected = EXPECTED_TYPES[table_name]

        for column, expected_dtype in expected.items():

            if column not in df.columns:
                continue

            series = df[column]

            if expected_dtype == "str":
                non_null = series.dropna()

                invalid = ~non_null.map(
                    lambda value: isinstance(value, str)
                )

                if invalid.any():
                    raise ValueError(
                        f"{table_name}.{column}: expected str values, "
                        f"found non-string values"
                    )

                continue

            actual_dtype = str(series.dtype)

            if actual_dtype != expected_dtype:
                raise ValueError(
                    f"{table_name}.{column}: expected {expected_dtype}, "
                    f"got {actual_dtype}"
                )

    @classmethod
    def validate(
        cls,
        table_name: str,
        df: pd.DataFrame,
        datasets: dict[str, pd.DataFrame],
    ) -> None:

        cls.validate_not_empty(
            table_name,
            df,
        )

        cls.validate_columns(
            table_name,
            df,
        )

        cls.validate_primary_key_nulls(
            table_name,
            df,
        )

        cls.validate_primary_key(
            table_name,
            df,
        )

        cls.validate_foreign_keys(
            table_name,
            df,
            datasets,
        )

        cls.validate_data_types(
            table_name,
            df,
        )
