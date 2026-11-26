from datetime import date
import random


class LoanEngine:
    """
    Simulates the monthly evolution of customer loans.

    Responsibilities:
    - Update remaining balance
    - Update remaining installments
    - Simulate missed payments
    - Detect default
    - Close fully repaid loans
    """

    def __init__(
        self,
        base_default_probability=0.015,
    ):
        self.base_default_probability = base_default_probability

    def simulate(
        self,
        loans,
        months=12,
    ):
        """
        Simulate loan evolution over several months.

        Parameters
        ----------
        loans : list[Loan]
        months : int

        Returns
        -------
        list[Loan]
        """

        for _ in range(months):

            for loan in loans:

                if not loan.is_active:
                    continue

                self._process_month(loan)

        return loans

    def _process_month(self, loan):

        if loan.remaining_installments <= 0:
            self._close_loan(loan)
            return

        # -----------------------------
        # Missed payment simulation
        # -----------------------------

        if random.random() < self.base_default_probability:

            loan.unpaid_installments += 1

            loan.cumulative_unpaid += loan.monthly_payment

            if loan.unpaid_installments >= 3:
                loan.is_in_default = True

            return

        # -----------------------------
        # Normal repayment
        # -----------------------------

        loan.remaining_installments -= 1

        loan.outstanding_amount = max(
            0,
            loan.outstanding_amount - loan.monthly_payment,
        )

        # successful payment
        if loan.unpaid_installments > 0:
            loan.unpaid_installments -= 1

        if loan.remaining_installments == 0:
            self._close_loan(loan)

    def _close_loan(self, loan):

        loan.is_active = False
        loan.outstanding_amount = 0
        loan.remaining_installments = 0