import pandas as pd


class DuplicateAnalyzer:

    DUPLICATE_KEYS = {
        "clients": ["id_client"],
        "credits": ["num_dossier"],
        "credits_avec_libelle": ["num_dossier"],
        "details_comptes": [
            "id_compte",
            "annee",
            "mois",
        ],
        "soldes": [
            "id_compte",
            "date_comptable",
        ],
        "pnb": [
            "id_client",
            "id_date",
        ],
        "transacions_clients": [
            "transaction_id",
        ],
        "transactions_monetique": [
            "micro_ref_num",
        ],
    }

    @staticmethod
    def analyze(
        datasets: dict[str, pd.DataFrame],
    ) -> pd.DataFrame:

        records = []

        for table, keys in DuplicateAnalyzer.DUPLICATE_KEYS.items():

            if table not in datasets:
                continue

            df = datasets[table]

            duplicate_count = int(
                df.duplicated(
                    subset=keys
                ).sum()
            )

            records.append(
                {
                    "table": table,
                    "key": ", ".join(keys),
                    "duplicates": duplicate_count,
                }
            )

        return pd.DataFrame(records)