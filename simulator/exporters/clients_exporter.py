from .base_exporter import BaseExporter


class ClientsExporter(BaseExporter):
    def transform(self):
        rows = []
        for c in self.data:
            if c.is_pme:
                market = "ENTREPRISES"
            elif c.persona == "MERCHANT":
                market = "PROFESSIONNELS"
            else:
                market = "PARTICULIERS"

            rows.append({
                "ANNEE": 2025,
                "MOIS": 1,
                "ID_CLIENT": c.customer_id,
                "DT_OUVERTURE": c.opening_date,
                "IND_FL_INACTIF": "O" if c.is_inactive else "N",
                "BEHAVIOR_PROFILE": c.behavior_profile,
                "CHURN_START_MONTH": c.churn_start_month,

                "ID_PROFILS_CLI_D": c.persona,
                "LIB_PROFILS_CLI_D": c.persona.replace("_", " ").title(),

                "CD_POSTALE_C": c.courrier_postal_code,
                "CD_POSTALE_D": c.domicile_postal_code,
                "CD_POSTALE_F": c.fiscal_postal_code,

                "ID_VILLE_C": c.courrier_city,
                "ID_VILLE_D": c.domicile_city,
                "ID_VILLE_F": c.fiscal_city,

                "ID_RUB": None,
                "LIB_COURT": c.segment[:20] if c.segment else None,

                "FL_MRE": "O" if c.is_mre else "N",
                "LIB_CLIENT_PPE": "O" if c.is_ppe else "N",
                "LIB_CLIENT_ERM": "N",

                "CD_PROFIL": c.persona,
                "FL_SEXE": c.gender,
                "ID_SITUATION_FAMSITUATION": c.marital_status,
                "IF_FAM": c.marital_status,

                "NB_ENFANT": c.children,
                "DT_NAISSANCE": c.birth_date,
                "ID_VILLE_NAIS": c.domicile_city,
                "ID_NATIONALITE": c.nationality,
                "LIB_PROFESSION": c.profession,

                "FL_LOG_PROP": "O" if c.owns_house else "N",
                "ID_GROUPE_CLI": c.segment,
                "FL_PME": "O" if c.is_pme else "N",

                "DT_CREATION_ENTREPRISE": c.company_creation_date,
                "MNT_CA": c.annual_turnover,
                "LIB_ANNEE_CA": "2025",
                "LIB_DEVISE": "MAD",
                "MNT_CAPITAL_ENTREPRISE": c.company_capital,

                "LIB_SECTEUR": c.sector,
                "ID_SECTEUR": c.sector,

                "LIB_SEGMENT": "Mass",
                "ID_SEGMENT": "MASS",
                "CD_SEGMENT_BHFM": "MASS",

                "LIB_TRANCHE_REV": _income_bracket(c.monthly_income),
                "CD_TRANCHES_AGES": _age_bracket(c.age),

                "ID_MARCHE": market,
                "ID_AGENCE": c.agency_id,
                "FL_BP": 0,
            })

        return rows


def _income_bracket(income):
    if income < 3000:
        return "< 3000 MAD"
    elif income < 6000:
        return "3000-6000 MAD"
    elif income < 10000:
        return "6000-10000 MAD"
    elif income < 20000:
        return "10000-20000 MAD"
    else:
        return "> 20000 MAD"


def _age_bracket(age):
    if age < 25:
        return "18-24"
    elif age < 35:
        return "25-34"
    elif age < 45:
        return "35-44"
    elif age < 55:
        return "45-54"
    elif age < 65:
        return "55-64"
    else:
        return "65+"
