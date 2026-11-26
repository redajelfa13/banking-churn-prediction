import pandas as pd


# Tables that must follow monthly snapshot consistency rules
SNAPSHOT_COLUMNS = {
    "details_comptes": ("annee", "mois"),
}


class FreshnessValidator:

    @staticmethod
    def get_latest_snapshot(
        table_name: str,
        df: pd.DataFrame
    ) -> str | None:

        if table_name not in SNAPSHOT_COLUMNS:
            return None

        year_col, month_col = SNAPSHOT_COLUMNS[table_name]

        latest = (
            df[[year_col, month_col]]
            .drop_duplicates()
            .sort_values(
                [year_col, month_col],
                ascending=False
            )
            .iloc[0]
        )

        return f"{latest[year_col]}-{int(latest[month_col]):02d}"


    @classmethod
    def validate(
        cls,
        datasets: dict[str, pd.DataFrame]
    ) -> dict[str, str]:

        snapshots = {}

        for table, df in datasets.items():

            snapshot = cls.get_latest_snapshot(
                table,
                df
            )

            if snapshot:
                snapshots[table] = snapshot


        # Only compare tables that are defined as monthly snapshots
        if len(set(snapshots.values())) > 1:
            raise ValueError(
                f"Snapshot mismatch detected: {snapshots}"
            )

        return snapshots
