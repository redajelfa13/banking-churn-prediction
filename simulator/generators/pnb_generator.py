from simulator.core.pnb import PNB


class PNBEngine:
    def generate(self, customer, accounts, loans, transactions, month, year,
                 prev_cum_pnb=0.0, prev_components=None):

        if prev_components is None:
            prev_components = {
                "int_brut_cre": 0.0,
                "chg_int_cre": 0.0,
                "int_dep_eco": 0.0,
                "chg_int_dep": 0.0,
                "com_percues": 0.0,
            }

        # 1. Commission income from actual transactions this month
        commission_income = 0.0
        for tx in transactions:
            if tx.operation == "CARD_PAYMENT":
                commission_income += tx.amount * 0.008
            elif tx.operation == "ATM_WITHDRAWAL":
                commission_income += tx.amount * 0.0005
            elif tx.operation == "BANK_TRANSFER" and tx.direction == "D":
                commission_income += tx.amount * 0.0015
            elif tx.operation == "DIRECT_DEBIT":
                commission_income += tx.amount * 0.0025
        # Behavioral erosion of commission revenue
        if customer.behavior_profile == "SLOW_BLEEDER":
            pass

        elif customer.behavior_profile == "DIGITAL_ABANDONMENT":
            months_since_churn = max(0, month - customer.churn_start_month + 1)
            if month >= customer.churn_start_month:
                commission_income *= max(
                    0.20,
                    1.00 - 0.12 * months_since_churn
                )

        elif customer.behavior_profile == "LIFE_CHANGE":
            commission_income *= max(0.30, 1.00 - 0.08 * month)

        elif customer.behavior_profile == "SALARY_STOP":
            if month >= customer.churn_start_month:
                commission_income *= 0.20
        # 2. Loan interest income
        interest_income = 0.0
        for loan in loans:
            if not getattr(loan, "is_active", True):
                continue

            rate = loan.interest_rate_annual / 12
            remaining = loan.n_installments_remaining
            amount = loan.amount_disbursed_mad

            paid_ratio = 1 - (
                remaining / max(loan.n_installments_total, 1)
            )
            remaining_balance = amount * (1 - paid_ratio)

            risk_multiplier = 1.0
            months_since_churn = max(
                0,
                month - customer.churn_start_month + 1
            )

            # Behavioral deterioration affects loan profitability
            if customer.behavior_profile == "SLOW_BLEEDER":
                if month >= customer.churn_start_month:
                    risk_multiplier *= max(
                        0.35,
                        1.00 - 0.12 * months_since_churn
                    )

            elif customer.behavior_profile == "DIGITAL_ABANDONMENT":
                if month >= customer.churn_start_month:
                    risk_multiplier *= max(
                        0.40,
                        1.00 - 0.10 * months_since_churn
                    )

            elif customer.behavior_profile == "LIFE_CHANGE":
                if month >= customer.churn_start_month:
                    risk_multiplier *= max(
                        0.40,
                        1.00 - 0.05 * months_since_churn
                    )

            elif customer.behavior_profile == "SALARY_STOP":
                if month >= customer.churn_start_month:
                    risk_multiplier *= 0.15
            # Existing loan quality penalties
            if loan.n_installments_unpaid >= 1:
                risk_multiplier *= 0.80

            if loan.n_installments_unpaid >= 2:
                risk_multiplier *= 0.70

            if loan.is_in_default:
                risk_multiplier *= 0.25

            interest_income += (
                remaining_balance
                * rate
                * risk_multiplier
            )
        # 3. Savings account interest cost
        interest_expense = 0.0
        for acc in accounts:
            if not acc.is_primary and acc.interest_rate_annual:
                bal = acc.initial_deposit_mad or 0.0
                interest_expense += bal * (acc.interest_rate_annual / 12)

        # 4. Monthly PNB
        pnb_mois = round(
    max(
        0.0,
        interest_income + commission_income - interest_expense,
    ),
    2,
)

        # 5. Cumulative — add monthly to previous cumulative
        cum_int_brut_cre = round(prev_components["int_brut_cre"] + interest_income, 2)
        cum_chg_int_cre  = round(prev_components["chg_int_cre"] + interest_income * 0.6, 2)
        cum_int_dep_eco  = round(prev_components["int_dep_eco"] + interest_expense, 2)
        cum_chg_int_dep  = round(prev_components["chg_int_dep"] + interest_expense * 0.4, 2)
        cum_com_percues  = round(prev_components["com_percues"] + commission_income, 2)
        pnb_cum          = round(prev_cum_pnb + pnb_mois, 2)

        return PNB(
            id_date=int(f"{year}{month:02d}"),
            customer_id=customer.customer_id,
            ind_pot_int_brut_cre=round(interest_income, 2),
            ind_chg_int_cre_eco=round(interest_income * 0.6, 2),
            ind_pot_int_dep_eco=round(interest_expense, 2),
            ind_chg_int_brut_dep=round(interest_expense * 0.4, 2),
            ind_com_percues=round(commission_income, 2),
            pnb_mois=pnb_mois,
            ind_pot_int_brut_cre_cum=cum_int_brut_cre,
            ind_chg_int_cre_eco_cum=cum_chg_int_cre,
            ind_pot_int_dep_eco_cum=cum_int_dep_eco,
            ind_chg_int_brut_dep_cum=cum_chg_int_dep,
            ind_com_percues_cum=cum_com_percues,
            pnb_cum=pnb_cum,
        )


def generate_pnb(customer, accounts, loans, transactions, month, year,
                 prev_cum_pnb=0.0, prev_components=None):
    engine = PNBEngine()
    return engine.generate(
        customer=customer,
        accounts=accounts,
        loans=loans,
        transactions=transactions,
        month=month,
        year=year,
        prev_cum_pnb=prev_cum_pnb,
        prev_components=prev_components,
    )
