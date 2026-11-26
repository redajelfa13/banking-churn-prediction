import pandas as pd
from .account_features import AccountFeatureBuilder
from .loan_features import LoanFeatureBuilder
from .pnb_features import PNBFeatureBuilder
from .transaction_features import TransactionFeatureBuilder
from .customer_features import CustomerFeatureBuilder


class FeatureBuilder:

    def build(
        self,
        datasets: dict[str, pd.DataFrame],
    ) -> pd.DataFrame:

        customer_features = CustomerFeatureBuilder().build(
            datasets["clients"]
        )
        transaction_features = TransactionFeatureBuilder().build(
            datasets["transacions_clients"]
        )
        loan_features = LoanFeatureBuilder().build(
            datasets["credits"]
        )
        account_features = AccountFeatureBuilder().build(
            datasets["details_comptes"]
        )
        pnb_features = PNBFeatureBuilder().build(
            datasets["pnb"]
        )   
        features = customer_features.merge(
        transaction_features,
        on="id_client",
        how="left",
    )
        features = features.merge(
            loan_features,
            on="id_client",
            how="left",
        )
        features = features.merge(
            account_features,
            on="id_client",
            how="left",
        )
        features = features.merge(
            pnb_features,
            on="id_client",
            how="left",
        )
        features= features.fillna(
            {
                "has_loan": 0,
                "n_loans": 0,
                "total_loan_amount": 0,
                "loan_stress": 0,
                "total_unpaid_installments": 0,
                "avg_loan_completion": 0,
                "is_in_default": 0,
            }
        )
        features = features.drop(
            columns=[
                "fl_pme",
                "has_company",
                "months_with_transactions",
                "months_without_transactions",
                "months_negative_pnb",
            ],
            errors="ignore",
        )


        return features
