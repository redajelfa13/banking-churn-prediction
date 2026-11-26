import pandas as pd
from scipy.stats import linregress


class TransactionFeatureBuilder:

    def build(self, transactions: pd.DataFrame) -> pd.DataFrame:
        tx = transactions.copy()
        tx_obs = tx[tx["tx_month"] <= 6].copy()

        if not tx_obs.empty:
            assert tx_obs["tx_month"].max() <= 6, (
                "LEAKAGE: transaction features use data beyond M6"
            )

        rows = []

        for client_id, group in tx_obs.groupby("id_client"):
            monthly_counts = (
                group.groupby("tx_month").size().reindex(range(1, 7), fill_value=0)
            )

            total = len(group)

            m1_m3 = monthly_counts.iloc[:3].sum()
            m4_m6 = monthly_counts.iloc[3:].sum()

            salary_months = group.loc[group["ope"] == "SALARY", "tx_month"].nunique()

            card_payment_count = (group["ope"] == "CARD_PAYMENT").sum()
            atm_count = (group["ope"] == "ATM_WITHDRAWAL").sum()
            direct_debit_count = (group["ope"] == "DIRECT_DEBIT").sum()

            total_tx_amount = group["mon"].sum()
            avg_tx_amount = group["mon"].mean()

            rows.append(
                {
                    "id_client": client_id,
                    "tx_count_total": total,
                    "tx_count_m1_m3": int(m1_m3),
                    "tx_count_m4_m6": int(m4_m6),
                    "tx_count_decline": (m4_m6 - m1_m3) / (m1_m3 + 1e-9),
                    "salary_months_count": int(salary_months),
                    "card_payment_count": int(card_payment_count),
                    "atm_count": int(atm_count),
                    "direct_debit_count": int(direct_debit_count),
                    "card_ratio": card_payment_count / (total + 1e-9),
                    "atm_ratio": atm_count / (total + 1e-9),
                    "direct_debit_ratio": direct_debit_count / (total + 1e-9),
                    "avg_tx_amount": avg_tx_amount,
                    "total_tx_amount": total_tx_amount,
                    "credit_tx_count": int((group["is_credit"] == 1).sum()),
                    "debit_tx_count": int((group["is_credit"] == 0).sum()),
                    "months_with_transactions": int(group["tx_month"].nunique()),
                    "months_without_transactions": 6 - int(group["tx_month"].nunique()),
                    "last_month_tx_count": int((group["tx_month"] == 6).sum()),
                    "tx_trend": float(
                        linregress(range(1, 7), monthly_counts.values).slope
                    ),
                }
            )

        features = pd.DataFrame(rows)
        return features