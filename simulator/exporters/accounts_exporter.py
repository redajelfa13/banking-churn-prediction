from collections import defaultdict
from .base_exporter import BaseExporter


class AccountsExporter(BaseExporter):
    def __init__(self, accounts, transactions):
        super().__init__(accounts)
        self.transactions = transactions

    def transform(self):
        # Build monthly credit/debit movement per (account, month)
        monthly_credit = defaultdict(float)
        monthly_debit = defaultdict(float)

        for tx in self.transactions:
            month = tx.booking_date.month
            year = tx.booking_date.year
            key = (tx.account_id, year, month)

            if tx.direction == "C":
                monthly_credit[key] += tx.amount
            else:
                monthly_debit[key] += tx.amount

        # Compute cumulative movements per account
        account_cum_credit = defaultdict(float)
        account_cum_debit = defaultdict(float)

        rows = []

        for acc in self.data:
            if not acc.is_primary:
                continue

            running_encours = acc.initial_deposit_mad or 0.0

            for month in range(1, 13):
                key = (acc.account_id, 2025, month)

                credit = monthly_credit.get(key, 0.0)
                debit = monthly_debit.get(key, 0.0)

                # Allow a realistic retail bank overdraft threshold (-3000 MAD)
                running_encours = max(
                    -3000.0,
                    running_encours + credit - debit
                )

                account_cum_credit[acc.account_id] += credit
                account_cum_debit[acc.account_id] += debit

                rows.append({
                    "ANNEE": 2025,
                    "MOIS": month,

                    "ID_COMPTE": acc.account_id,
                    "ID_CLIENT": acc.customer_id,

                    "AGENCE_COMPTE": acc.agency_id,
                    "DEVISE_COMPTE": acc.currency,

                    "DT_OUV_CPT": acc.opening_date,
                    "DT_FERM_CPT": acc.closing_date,
                    "DT_INST_FERM": None,
                    "FL_INST_FERM": "N",

                    "LIB_TYP_CPT": acc.product_label,
                    "ID_CHAPITRE": acc.product_code,

                    "FL_FERM_CPT": "N" if acc.is_active else "O",

                    "DT_DERN_CREDIT": None,
                    "DT_DERN_DEBIT": None,

                    "FL_SENS_CPT": "C" if credit >= debit else "D",

                    "ENCOURS_MOYEN_MENSUEL": round(running_encours, 2),
                    "ENCOURS_MOYEN_CUMULE": round(running_encours, 2),
                    "ENCOURS_FIN_PERIODE": round(running_encours, 2),

                    "MOUV_CREDITEUR_MENSUEL_MOYEN": round(credit, 2),
                    "MOUV_DEBITEUR_MENSUEL_MOYEN": round(debit, 2),

                    "MOUV_CREDITEUR_MENSUEL_CUMULE": round(
                        account_cum_credit[acc.account_id], 2
                    ),
                    "MOUV_DEBITEUR_MENSUEL_CUMULE": round(
                        account_cum_debit[acc.account_id], 2
                    ),
                })

        return rows
