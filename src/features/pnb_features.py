import pandas as pd
from scipy.stats import linregress


class PNBFeatureBuilder:

    def build(
        self,
        pnb: pd.DataFrame,
    ) -> pd.DataFrame:

        df = pnb.copy()

        # Observation window only M1-M6
        pnb_obs = df[
            df["mois"] <= 6
        ].copy()

        if not pnb_obs.empty:
            assert (
                pnb_obs["mois"].max() <= 6
            ), "LEAKAGE: PNB features use data beyond M6"

        rows = []

        for client_id, group in pnb_obs.groupby("id_client"):

            monthly_pnb = (
                group
                .groupby("mois")["pnb_mois"]
                .sum()
                .reindex(range(1, 7), fill_value=0)
            )

            monthly_commission = (
                group
                .groupby("mois")["ind_com_percues"]
                .sum()
                .reindex(range(1, 7), fill_value=0)
            )

            first_3 = monthly_pnb.iloc[:3].mean()
            last_3 = monthly_pnb.iloc[3:].mean()

            rows.append(
                {
                    "id_client": client_id,

                    "pnb_mean": monthly_pnb.mean(),

                    "pnb_total": monthly_pnb.sum(),

                    "pnb_slope": linregress(
                        range(1, 7),
                        monthly_pnb.values
                    ).slope,

                    "pnb_min": monthly_pnb.min(),

                    "pnb_first_3_mean": first_3,

                    "pnb_last_3_mean": last_3,
                    "pnb_decline_ratio": (
                        max(
                            -1.0,
                            min(
                                1.0,
                                (first_3 - last_3) / first_3
                            )
                        )
                        if first_3 > 0
                        else 0.0
                    ),

                    

                    "commission_total": (
                        monthly_commission.sum()
                    ),

                    "months_negative_pnb": (
                        (monthly_pnb < 0).sum()
                    ),
                }
            )

        return pd.DataFrame(rows)