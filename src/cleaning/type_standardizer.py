import pandas as pd


class TypeStandardizer:

    @staticmethod
    def audit(
        datasets: dict[str, pd.DataFrame]
    ) -> pd.DataFrame:

        records = []

        for table, df in datasets.items():

            for column in df.columns:

                records.append(
                    {
                        "table": table,
                        "column": column,
                        "dtype": str(df[column].dtype),
                        "unique_values": int(
                            df[column].nunique()
                        ),
                    }
                )

        return pd.DataFrame(records)