import pandas as pd
import numpy as np


class DataCleaner:

    def clean_all(
        self,
        datasets: dict[str, pd.DataFrame]
    ) -> dict[str, pd.DataFrame]:

        cleaned = {}

        for name, df in datasets.items():

            method = getattr(
                self,
                f"clean_{name}",
                None
            )

            if method:
                cleaned[name] = method(df.copy())
            else:
                cleaned[name] = df.copy()

        return cleaned

    def clean_clients(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:

        # Normalize text columns
        text_cols = df.select_dtypes(
            include="object"
        ).columns

        for col in text_cols:
            df[col] = (
                df[col]
                .astype(str)
                .str.strip()
            )

        # Normalize date columns explicitly.
        # Some datasets may load these as Arrow string dtypes.
        df["dt_naissance"] = pd.to_datetime(
            df["dt_naissance"],
            errors="coerce"
        )

        df["dt_ouverture"] = pd.to_datetime(
            df["dt_ouverture"],
            errors="coerce"
        )

        df["dt_creation_entreprise"] = pd.to_datetime(
            df["dt_creation_entreprise"],
            errors="coerce"
        )

        # Remove leakage column
        """
        df = df.drop(
            columns=["ind_fl_inactif"],
            errors="ignore"
        )
        """

        # Remove useless technical column
        df = df.drop(
            columns=["id_rub"],
            errors="ignore"
        )

        # Binary flags
        binary_cols = [
            "fl_mre",
            "fl_pme",
            "lib_client_ppe",
            "fl_log_prop",
        ]

        for col in binary_cols:
            if col in df.columns:
                df[col] = (
                    df[col]
                    .map({
                        "O": 1,
                        "N": 0
                    })
                    .fillna(0)
                    .astype(int)
                )

        # Gender
        df["fl_sexe"] = (
            df["fl_sexe"]
            .map({
                "M": 1,
                "F": 0
            })
            .fillna(0)
            .astype(int)
        )

        # Marital status
        marital_map = {
            "Single": 0,
            "Married": 1,
            "Divorced": 2,
            "Widowed": 3,
        }

        df["marital_status_encoded"] = (
            df["id_situation_famsituation"]
            .map(marital_map)
            .fillna(-1)
            .astype(int)
        )

        reference_date = pd.Timestamp(
            "2025-01-01"
        )

        df["age"] = (
            (
                reference_date
                -
                df["dt_naissance"]
            )
            .dt.days
            /
            365.25
        )

        # Business rule
        df["age"] = df["age"].clip(
            lower=18,
            upper=100
        )

        df["relationship_years"] = (
            (
                reference_date
                -
                df["dt_ouverture"]
            )
            .dt.days
            /
            365.25
        )

        df["relationship_years"] = (
            df["relationship_years"]
            .clip(lower=0)
        )

        income_map = {
            "< 3000 MAD": 0,
            "3000-6000 MAD": 1,
            "6000-10000 MAD": 2,
            "10000-20000 MAD": 3,
            "> 20000 MAD": 4,
        }

        df["income_bracket_encoded"] = (
            df["lib_tranche_rev"]
            .map(income_map)
            .fillna(-1)
            .astype(int)
        )

        age_map = {
            "18-24": 0,
            "25-34": 1,
            "35-44": 2,
            "45-54": 3,
            "55-64": 4,
            "65+": 5,
        }

        df["age_bracket_encoded"] = (
            df["cd_tranches_ages"]
            .map(age_map)
            .fillna(-1)
            .astype(int)
        )

        df["has_company"] = (
            df["dt_creation_entreprise"]
            .notna()
            .astype(int)
        )

        return df

    def clean_details_comptes(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:

        df = df.drop(
            columns=[
                "dt_ferm_cpt",
                "dt_inst_ferm",
                "dt_dern_credit",
                "dt_dern_debit",
            ],
            errors="ignore"
        )

        # Preserve overdraft behavior
        df["has_overdraft"] = (
            df["encours_fin_periode"] < 0
        ).astype(int)

        # Only cap extreme positive values
        cap_cols = [
            "encours_moyen_mensuel",
            "encours_moyen_cumule",
            "encours_fin_periode",
            "mouv_crediteur_mensuel_moyen",
            "mouv_debiteur_mensuel_moyen",
            "mouv_crediteur_mensuel_cumule",
            "mouv_debiteur_mensuel_cumule",
        ]

        for col in cap_cols:

            if col in df.columns:

                upper = df[col].quantile(0.99)

                df[col] = df[col].clip(
                    upper=upper
                )

        df["fl_sens_cpt"] = (
            df["fl_sens_cpt"]
            .map({
                "C": 1,
                "D": 0
            })
            .fillna(0)
            .astype(int)
        )

        df["is_closed"] = (
            df["fl_ferm_cpt"]
            .map({
                "O": 1,
                "N": 0
            })
            .fillna(0)
            .astype(int)
        )

        return df

    def clean_pnb(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:

        df["id_date"] = (
            df["id_date"]
            .astype(str)
        )

        df["date_key"] = (
            df["id_date"]
            .str.extract(r"(\d{6})$")
            [0]
        )

        df["annee"] = (
            df["date_key"]
            .str[:4]
            .astype(int)
        )

        df["mois"] = (
            df["date_key"]
            .str[4:6]
            .astype(int)
        )

        df = df.drop(
            columns=["date_key"],
        )

        upper = df["pnb_mois"].quantile(
            0.99
        )

        df["pnb_mois"] = (
            df["pnb_mois"]
            .clip(
                lower=0,
                upper=upper
            )
            .fillna(0)
        )

        return df

    def clean_transacions_clients(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:

        df["is_credit"] = (
            df["sens"]
            .map({
                "C": 1,
                "D": 0
            })
            .fillna(0)
            .astype(int)
        )

        upper = df["mon"].quantile(
            0.999
        )

        df["is_large_transaction"] = (
            df["mon"] > upper
        ).astype(int)

        df["dco"] = pd.to_datetime(
            df["dco"],
            errors="coerce"
        )

        df["tx_month"] = df["dco"].dt.month
        df["tx_year"] = df["dco"].dt.year

        return df

    def clean_credits(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:

        for col in [
            "mnt_impayes",
            "cumul_impayes",
        ]:
            df[col] = (
                df[col]
                .fillna(0)
            )

        df["is_in_default"] = (
            df["nb_echeances_impayes"]
            > 0
        ).astype(int)

        df["default_severity"] = pd.cut(
            df["nb_echeances_impayes"],
            bins=[
                -1,
                0,
                1,
                999
            ],
            labels=[
                0,
                1,
                2
            ]
        ).astype(int)

        denominator = (
            df["nb_echeances_cumul"]
            +
            df["nb_echeances_restant"]
        )

        df["loan_completion_ratio"] = (
            df["nb_echeances_cumul"]
            /
            denominator.replace(
                0,
                np.nan
            )
        ).fillna(0)

        return df
