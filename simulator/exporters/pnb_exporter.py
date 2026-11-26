from .base_exporter import BaseExporter


class PNBExporter(BaseExporter):

    def transform(self):

        rows = []

        for p in self.data:

            rows.append({
                # ================= IDENTIFIERS =================
                "ID_DATE": p.id_date,
                "ID_CLIENT": p.customer_id,

                # ================= MONTHLY PNB COMPONENTS =================
                "IND_POT_INT_BRUT_CRE": p.ind_pot_int_brut_cre,
                "IND_CHG_INT_CRE_ECO": p.ind_chg_int_cre_eco,
                "IND_POT_INT_DEP_ECO": p.ind_pot_int_dep_eco,
                "IND_CHG_INT_BRUT_DEP": p.ind_chg_int_brut_dep,
                "IND_COM_PERCUES": p.ind_com_percues,

                # ================= TOTAL MONTHLY PNB =================
                "PNB_MOIS": p.pnb_mois,

                # ================= CUMULATIVE COMPONENTS =================
                "IND_POT_INT_BRUT_CRE_CUM": p.ind_pot_int_brut_cre_cum,
                "IND_CHG_INT_CRE_ECO_CUM": p.ind_chg_int_cre_eco_cum,
                "IND_POT_INT_DEP_ECO_CUM": p.ind_pot_int_dep_eco_cum,
                "IND_CHG_INT_BRUT_DEP_CUM": p.ind_chg_int_brut_dep_cum,
                "IND_COM_PERCUES_CUM": p.ind_com_percues_cum,

                # ================= TOTAL CUMULATIVE PNB =================
                "PNB_CUM": p.pnb_cum,
            })

        return rows