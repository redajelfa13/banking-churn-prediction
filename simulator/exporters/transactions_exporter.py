from .base_exporter import BaseExporter


class TransactionsExporter(BaseExporter):

    def transform(self):

        rows = []

        for t in self.data:

            rows.append({
                # ===== PRIMARY KEY =====
                "TRANSACTION_ID": t.transaction_id,

                # ===== IDs =====
                "ID_CLIENT": t.customer_id,
                "ID_COMPTENUMERO": t.account_id,
                "ID_AGENCE": t.agency_id,
                "ID_DEVISE": t.currency,

                # ===== TIME =====
                "ID_DATE": t.date_id,
                "DCO": t.booking_date,
                "DVA": t.value_date,

                # ===== AMOUNT =====
                "MON": t.amount,
                "SENS": t.direction,

                # ===== BUSINESS =====
                "LIB": t.merchant_label or t.merchant_category,
                "ETA": t.status,
                "OPE": t.operation,
            })

        return rows
