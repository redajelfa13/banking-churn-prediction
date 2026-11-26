from .base_exporter import BaseExporter


class LoansExporter(BaseExporter):

    def transform(self):
        return self.export_credits()

    # =========================
    # TABLE 1: credits
    # =========================
    def export_credits(self):

        rows = []

        for l in self.data:

            rows.append({
                # ===== IDENTIFIERS =====
                "ID_CLIENT": l.customer_id,
                "NUM_DOSSIER": l.loan_id,
                "AGENCE_DOSSIER": l.agency_id,

                # ===== DATES =====
                "DATE_DEBLOCAGE": l.disbursement_date,
                "DATE_PREMIERE_ECHEANCE": l.first_installment_date,
                "DATE_DERNIERE_ECHEANCE": l.last_installment_date,

                # ===== FINANCIAL =====
                "MONTANT_DEBLOQUE": l.amount_disbursed_mad,
                "MNT_ENCOURS": round(l.amount_disbursed_mad * l.n_installments_remaining / max(l.n_installments_total, 1), 2),
                "MNT_IMPAYES": l.cumulative_unpaid_mad,

                # ===== SCHEDULE =====
                "NB_ECHEANCES_CUMUL": l.n_installments_total - l.n_installments_remaining,
                "NB_ECHEANCES_RESTANT": l.n_installments_remaining,
                "NB_ECHEANCES_IMPAYES": l.n_installments_unpaid,
                "CUMUL_IMPAYES": l.cumulative_unpaid_mad,
            })

        return rows

    # =========================
    # TABLE 2: credits_avec_libelle
    # =========================
    def export_credits_libelle(self):

        rows = []

        for l in self.data:

            rows.append({
                # ===== KEYS =====
                "ID_CLIENT": l.customer_id,
                "NUM_DOSSIER": l.loan_id,

                # ===== BUSINESS LABEL =====
                "LIBELLE_CREDIT": l.loan_type.replace("_", " ").title(),

                # ===== CLASSIFICATION =====
                "TYPE_PRET": l.loan_type,

                # ===== DATES =====
                "DATE_OUVERTURE": l.disbursement_date,
                "DATE_MISE_PLACE": l.disbursement_date,
                "DATE_PREMIERE_ECHEANCE": l.first_installment_date,
                "DATE_DERNIERE_ECHEANCE": l.last_installment_date,

                # ===== STATUS =====
                "ETAT_DOSSIER": "ACTIVE" if l.is_active else "CLOSED",

                # ===== FINANCIAL DETAILS =====
                "TAUX_INTERET": l.interest_rate_annual,
                "CUMUL_IMPAYES": l.cumulative_unpaid_mad,
                "MONTANT_ECHEANCE": l.monthly_payment_mad,
                "NOMBRE_ECHEANCE": l.n_installments_total,
                "NB_ECHEANCES_RESTANT": l.n_installments_remaining,
                "NB_ECHEANCES_IMPAYES": l.n_installments_unpaid,
                "EN_DEFAUT": l.is_in_default,
            })

        return rows