import pandas as pd
from .missing_rules import MISSING_RULES

class MissingDataAnalyzer:

    @staticmethod
    def analyze(
        datasets: dict[str, pd.DataFrame]
    ) -> pd.DataFrame:

        records = []

        for table_name, df in datasets.items():

            for column in df.columns:

                null_count = int(
                    df[column].isnull().sum()
                )

                if null_count > 0:

                    records.append(
                        {
                            "table": table_name,
                            "column": column,
                            "null_count": null_count,
                            "null_percentage": round(
                                null_count / len(df) * 100,
                                2
                            ),
                            "dtype": str(
                                df[column].dtype
                            ),
                            "action": (
                                MISSING_RULES
                                .get(table_name, {})
                                .get(column, {})
                                .get("action", "NOT_DEFINED")
                            ),
                        }
                    )

        return pd.DataFrame(records)