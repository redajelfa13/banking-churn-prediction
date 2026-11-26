import pandas as pd

from .standardization_rules import TYPE_RULES


class TypeConverter:

    @staticmethod
    def convert_column(
        series: pd.Series,
        target_type: str,
    ) -> pd.Series:

        if target_type == "string":

            return (
                series
                .astype("string")
                .str.strip()
            )

        if target_type == "datetime":

            return pd.to_datetime(
                series,
                errors="coerce"
            )

        if target_type == "numeric":

            return pd.to_numeric(
                series,
                errors="coerce"
            )

        if target_type == "integer":

            return (
                pd.to_numeric(
                    series,
                    errors="coerce"
                )
                .fillna(0)
                .astype(int)
            )

        return series


    @classmethod
    def apply(
        cls,
        datasets: dict[str, pd.DataFrame],
    ) -> dict[str, pd.DataFrame]:

        standardized = {}

        for table, df in datasets.items():

            df = df.copy()

            rules = TYPE_RULES.get(
                table,
                {}
            )

            for column, target_type in rules.items():

                if column in df.columns:

                    df[column] = cls.convert_column(
                        df[column],
                        target_type,
                    )

            standardized[table] = df

        return standardized
