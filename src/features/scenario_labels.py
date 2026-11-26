import pandas as pd


class ScenarioLabelBuilder:

    def build(
        self,
        features: pd.DataFrame,
        datasets: dict[str, pd.DataFrame],
    ) -> pd.DataFrame:

        df = features.copy()

        # ======================================================
        # Scenario 1: Inactivity
        # ======================================================

        transactions = datasets["transacions_clients"]

        prediction_months = [7, 8, 9]

        inactivity = (
            transactions[
                transactions["tx_month"].isin(prediction_months)
            ]
            .groupby("id_client")
            .size()
            .rename("tx_last_3_months")
            .reset_index()
        )

        df = df.merge(
            inactivity,
            on="id_client",
            how="left",
        )

        df["tx_last_3_months"] = (
            df["tx_last_3_months"]
            .fillna(0)
        )

        df["is_churn_inactivity_3_months"] = (
            df["tx_last_3_months"] == 0
        ).astype(int)

        df = df.drop(
            columns=["tx_last_3_months"],
        )


        # ======================================================
        # Scenario 2: Relationship weakening
        # ======================================================

        accounts = datasets["details_comptes"]

        balance = (
            accounts
            .groupby(
                ["id_client", "mois"]
            )["encours_fin_periode"]
            .mean()
            .reset_index()
        )

        balance_change = []

        for client_id, group in balance.groupby("id_client"):

            monthly = (
                group
                .set_index("mois")
                ["encours_fin_periode"]
                .reindex(range(1, 10), fill_value=0)
            )

            observation = monthly.loc[4:6].mean()
            prediction = monthly.loc[7:9].mean()

            drop_ratio = (
                (observation - prediction) / observation
                if observation > 0
                else 0
            )

            balance_change.append(
                {
                    "id_client": client_id,
                    "balance_drop_ratio": drop_ratio,
                }
            )

        balance_change = pd.DataFrame(balance_change)

        df = df.merge(
            balance_change,
            on="id_client",
            how="left",
        )

        df["is_churn_relationship_weakening_balance_drop"] = (
            df["balance_drop_ratio"] > 0.70
        ).astype(int)

        df = df.drop(
            columns=["balance_drop_ratio"],
        )


        # ======================================================
        # Scenario 3: Profitability loss
        # ======================================================

        pnb = datasets["pnb"]

        pnb_change = []

        for client_id, group in pnb.groupby("id_client"):

            monthly = (
                group
                .groupby("mois")["pnb_mois"]
                .sum()
                .reindex(range(1, 10), fill_value=0)
            )

            observation = monthly.loc[4:6].mean()
            prediction = monthly.loc[7:9].mean()

            drop_ratio = (
                (observation - prediction) / observation
                if observation > 0
                else 0
            )

            pnb_change.append(
                {
                    "id_client": client_id,
                    "pnb_drop_ratio": drop_ratio,
                }
            )

        pnb_change = pd.DataFrame(pnb_change)

        df = df.merge(
            pnb_change,
            on="id_client",
            how="left",
        )

        df["is_churn_profitability_loss_pnb_drop"] = (
            df["pnb_drop_ratio"] > 0.60
        ).astype(int)

        df = df.drop(
            columns=["pnb_drop_ratio"],
        )


        # ======================================================
        # Global churn target
        # ======================================================

        df["is_churn"] = (
            (
                df["is_churn_inactivity_3_months"]
                |
                df["is_churn_relationship_weakening_balance_drop"]
                |
                df["is_churn_profitability_loss_pnb_drop"]
            )
        ).astype(int)


        return df
