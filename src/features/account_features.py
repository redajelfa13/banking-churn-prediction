import pandas as pd
from scipy.stats import linregress


class AccountFeatureBuilder:

    def build(
        self,
        details_comptes: pd.DataFrame,
    ) -> pd.DataFrame:

        dc = details_comptes.copy()

        # Observation window only: M1-M6
        dc_obs = dc[
            dc["mois"] <= 6
        ].copy()

        assert (
            dc_obs["mois"].max() <= 6
        ), "LEAKAGE: account features use data beyond M6"

        # Multiple accounts -> client/month aggregation
        monthly = (
            dc_obs
            .groupby(
                ["id_client", "mois"],
                as_index=False
            )
            .agg(
                encours=(
                    "encours_moyen_mensuel",
                    "sum"
                ),
                mouv_credit=(
                    "mouv_crediteur_mensuel_moyen",
                    "sum"
                ),
                mouv_debit=(
                    "mouv_debiteur_mensuel_moyen",
                    "sum"
                ),
            )
        )

        rows = []

        for client_id, group in monthly.groupby("id_client"):

            group = group.sort_values("mois")

            encours = (
                group
                .set_index("mois")["encours"]
                .reindex(range(1, 7), fill_value=0)
            )

            first_3 = encours.iloc[:3].mean()
            last_3 = encours.iloc[3:].mean()

            credit_total = group["mouv_credit"].sum()
            debit_total = group["mouv_debit"].sum()

            rows.append(
                {
                    "id_client": client_id,

                    "encours_mean": encours.mean(),
                    "encours_std": encours.std(),
                    "encours_min": encours.min(),
                    "encours_max": encours.max(),

                    "encours_slope": linregress(
                        range(1, 7),
                        encours.values
                    ).slope,

                    "encours_pct_change": (
                        encours.iloc[-1]
                        - encours.iloc[0]
                    ) / (
                        encours.iloc[0] + 1e-9
                    ),

                    "encours_first_3_mean": first_3,
                    "encours_last_3_mean": last_3,

                    "encours_decline_ratio": (
                        last_3 /
                        (first_3 + 1e-9)
                    ),

                    "mouv_credit_total": credit_total,
                    "mouv_debit_total": debit_total,

                    "mouv_ratio": (
                        credit_total /
                        (debit_total + 1e-9)
                    ),

                    "months_negative_encours": (
                        (encours < 0).sum()
                    ),
                }
            )

        return pd.DataFrame(rows)