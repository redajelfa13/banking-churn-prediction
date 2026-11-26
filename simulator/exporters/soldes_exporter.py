from .base_exporter import BaseExporter


class SoldesExporter(BaseExporter):
    """
    Generates the soldes table — one row per account per month.
    Derived directly from details_comptes.
    """

    def transform(self):
        rows = []

        for row in self.data:
            rows.append({
                "ID_COMPTE": row["ID_COMPTE"],
                "ID_CLIENT": row["ID_CLIENT"],
                "ID_AGENCE": row["AGENCE_COMPTE"],
                "ID_DEVISE": row["DEVISE_COMPTE"],
                "SOLDE": row["ENCOURS_FIN_PERIODE"],
                "DATE_COMPTABLE": f"2025-{int(row['MOIS']):02d}-28",
            })

        return rows
