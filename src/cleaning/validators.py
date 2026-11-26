import pandas as pd


class CleaningValidator:

    @staticmethod
    def validate_row_counts(
        raw: dict[str, pd.DataFrame],
        cleaned: dict[str, pd.DataFrame],
    ) -> list[str]:

        report = []

        for name in raw:

            raw_rows = len(raw[name])
            clean_rows = len(cleaned[name])

            status = (
                "PASS"
                if raw_rows == clean_rows
                else "FAIL"
            )

            report.append(
                f"{name:<25} "
                f"{raw_rows:>10,} -> "
                f"{clean_rows:>10,} "
                f"{status}"
            )

        return report

    @staticmethod
    def validate_nulls(
        cleaned: dict[str, pd.DataFrame],
    ) -> tuple[list[str], pd.Series]:

        report = []

        for name, df in cleaned.items():

            total_nulls = int(
                df.isnull()
                .sum()
                .sum()
            )

            report.append(
                f"{name:<25} "
                f"null values: {total_nulls:,}"
            )

        clients_nulls = (
            cleaned["clients"]
            .isnull()
            .sum()
        )

        clients_nulls = clients_nulls[
            clients_nulls > 0
        ]

        return report, clients_nulls