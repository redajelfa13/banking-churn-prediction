from simulator.core.pnb import PNB


class PNBEngine:
    """
    Computes monthly Product Net Banking (PNB)
    for each customer.
    """

    def compute(
        self,
        customer,
        accounts,
        loans,
        transactions,
        id_date,
        previous_cumulative=None,
    ):
        """
        Parameters
        ----------
        customer : Customer
        accounts : list[Account]
        loans : list[Loan]
        transactions : list[Transaction]
        id_date : int (YYYYMM)
        previous_cumulative : PNB | None

        Returns
        -------
        PNB
        """

        # ----------------------------------
        # Interest earned on customer loans
        # ----------------------------------

        gross_credit_interest = 0

        for loan in loans:

            if not loan.is_active:
                continue

            monthly_interest = (
                loan.amount_disbursed_mad
                * loan.interest_rate_annual
                / 100
                / 12
            )

            gross_credit_interest += monthly_interest

        # ----------------------------------
        # Interest paid on savings products
        # ----------------------------------

        deposit_interest = 0

        for account in accounts:

            if account.product_code in (
                "CSC",
                "DAT",
            ):

                deposit_interest += (
                    account.initial_deposit_mad
                    * (account.interest_rate_annual or 0.0)
                    / 100
                    / 12
                )

        # ----------------------------------
        # Account maintenance fees
        # ----------------------------------

        account_fees = 0.0

        # ----------------------------------
        # Transaction commissions
        # ----------------------------------

        transaction_commissions = 0

        for trx in transactions:

            transaction_commissions += abs(
                trx.amount
            ) * 0.002

        # ----------------------------------
        # Monthly PNB
        # ----------------------------------

        monthly_pnb = (
            gross_credit_interest
            + account_fees
            + transaction_commissions
            - deposit_interest
        )

        # ----------------------------------
        # Cumulative values
        # ----------------------------------

        if previous_cumulative is None:

            cum_credit_interest = gross_credit_interest
            cum_deposit_interest = deposit_interest
            cum_commissions = transaction_commissions
            cum_pnb = monthly_pnb

        else:

            cum_credit_interest = (
                previous_cumulative.ind_pot_int_brut_cre_cum
                + gross_credit_interest
            )

            cum_deposit_interest = (
                previous_cumulative.ind_chg_int_brut_dep_cum
                + deposit_interest
            )

            cum_commissions = (
                previous_cumulative.ind_com_percues_cum
                + transaction_commissions
            )

            cum_pnb = (
                previous_cumulative.pnb_cum
                + monthly_pnb
            )

        # ----------------------------------
        # Return PNB object
        # ----------------------------------

        return PNB(

            id_date=id_date,

            customer_id=customer.customer_id,

            ind_pot_int_brut_cre=gross_credit_interest,

            ind_chg_int_cre_eco=0,

            ind_pot_int_dep_eco=0,

            ind_chg_int_brut_dep=deposit_interest,

            ind_com_percues=transaction_commissions
            + account_fees,

            pnb_mois=monthly_pnb,

            ind_pot_int_brut_cre_cum=cum_credit_interest,

            ind_chg_int_cre_eco_cum=0,

            ind_pot_int_dep_eco_cum=0,

            ind_chg_int_brut_dep_cum=cum_deposit_interest,

            ind_com_percues_cum=cum_commissions,

            pnb_cum=cum_pnb,

        )