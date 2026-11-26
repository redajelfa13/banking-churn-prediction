import pandas as pd


class ReferentialIntegrityChecker:

    @staticmethod
    def check(
        cleaned: dict[str, pd.DataFrame],
    ) -> dict:

        clients = set(
            cleaned["clients"]["id_client"]
        )

        accounts = set(
            cleaned["details_comptes"]["id_compte"]
        )

        checks = [
            (
                "credits.id_client",
                cleaned["credits"]["id_client"],
                clients,
            ),
            (
                "credits_avec_libelle.id_client",
                cleaned["credits_avec_libelle"]["id_client"],
                clients,
            ),
            (
                "pnb.id_client",
                cleaned["pnb"]["id_client"],
                clients,
            ),
            (
                "soldes.id_client",
                cleaned["soldes"]["id_client"],
                clients,
            ),
            (
                "details_comptes.id_client",
                cleaned["details_comptes"]["id_client"],
                clients,
            ),
            (
                "transactions_monetique.id_client",
                cleaned["transactions_monetique"]["id_client"],
                clients,
            ),
            (
                "transacions_clients.id_client",
                cleaned["transacions_clients"]["id_client"],
                clients,
            ),
            (
                "soldes.id_compte",
                cleaned["soldes"]["id_compte"],
                accounts,
            ),
            (
                "transacions_clients.id_comptenumero",
                cleaned["transacions_clients"]["id_comptenumero"],
                accounts,
            ),
        ]

        report = {}

        for name, values, parent in checks:
            report[name] = int(
                (~values.isin(parent)).sum()
            )

        return report
