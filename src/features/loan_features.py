import pandas as pd


class LoanFeatureBuilder:

    def build(
        self,
        credits: pd.DataFrame,
    ) -> pd.DataFrame:

        loans = credits.copy()

        rows = []

        for client_id, group in loans.groupby("id_client"):

            rows.append(
                {
                    "id_client": client_id,

                    "has_loan": 1,

                    "n_loans": len(group),

                    "total_loan_amount": (
                        group["montant_debloque"]
                        .sum()
                    ),


                    "avg_loan_completion": (
                        group["loan_completion_ratio"]
                        .mean()
                    ),
                }
            )

        features = pd.DataFrame(rows)

        return features