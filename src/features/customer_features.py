import pandas as pd


class CustomerFeatureBuilder:

    def build(
        self,
        clients: pd.DataFrame
    ) -> pd.DataFrame:

        features = clients.copy()

        keep_cols = [
            "id_client",
            "age",
            "relationship_years",
            "income_bracket_encoded",
            "age_bracket_encoded",
            "marital_status_encoded",
            "fl_mre",
            "fl_pme",
            "fl_log_prop",
            "has_company",

            # Churn scenario labels
            "is_churn_scenario_1",
            "is_churn_scenario_2",
            "is_churn_scenario_3",
        ]

        features = features[
            [
                col
                for col in keep_cols
                if col in features.columns
            ]
        ]

        return features
