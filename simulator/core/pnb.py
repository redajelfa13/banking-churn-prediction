from dataclasses import dataclass


@dataclass
class PNB:

    id_date: int

    customer_id: str

    # Monthly values

    ind_pot_int_brut_cre: float

    ind_chg_int_cre_eco: float

    ind_pot_int_dep_eco: float

    ind_chg_int_brut_dep: float

    ind_com_percues: float

    pnb_mois: float

    # Cumulative values

    ind_pot_int_brut_cre_cum: float

    ind_chg_int_cre_eco_cum: float

    ind_pot_int_dep_eco_cum: float

    ind_chg_int_brut_dep_cum: float

    ind_com_percues_cum: float

    pnb_cum: float