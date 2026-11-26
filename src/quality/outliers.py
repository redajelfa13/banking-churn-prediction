import pandas as pd


class OutlierAnalyzer:

    @staticmethod
    def analyze(
        datasets: dict[str, pd.DataFrame],
    ) -> pd.DataFrame:

        records = []

        for table, df in datasets.items():

            numeric = df.select_dtypes(
                include="number"
            )

            for column in numeric.columns:
                if numeric[column].nunique() <= 10:
                    continue
                q1 = numeric[column].quantile(0.25)
                q3 = numeric[column].quantile(0.75)

                iqr = q3 - q1

                lower = q1 - 1.5 * iqr
                upper = q3 + 1.5 * iqr

                outliers = (
                    (numeric[column] < lower)
                    | (numeric[column] > upper)
                ).sum()

                records.append(
                    {
                        "table": table,
                        "column": column,
                        "outliers": int(outliers),
                        "percentage": round(
                            outliers / len(df) * 100,
                            2,
                        ),
                    }
                )

        report = pd.DataFrame(records)

        return report.sort_values(
            "percentage",
            ascending=False,
        )