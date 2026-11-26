from simulator.engines.transaction_engine import TransactionEngine
from simulator.engines.loan_engine import LoanEngine
from simulator.engines.pnb_engine import PNBEngine
from simulator.engines.customer_state_engine import CustomerStateEngine


class BehaviorEngine:
    """
    Simulates one complete month of customer behaviour.

    Workflow:

        Transactions
            ↓
        Loans
            ↓
        PNB
            ↓
        customer state
    """

    def __init__(self):

        self.transaction_engine = TransactionEngine()
        self.loan_engine = LoanEngine()
        self.pnb_engine = PNBEngine()
        self.customer_state_engine = CustomerStateEngine()

    def simulate_month(
        self,
        customer,
        accounts,
        loans,
        merchants,
        period,
        previous_pnb=None,
    ):

        # ----------------------------
        # Transactions
        # ----------------------------

        transactions = self.transaction_engine.generate_transactions(
            customer=customer,
            accounts=accounts,
            merchants=merchants,
            period=period,
        )

        # ----------------------------
        # Update loans
        # ----------------------------

        updated_loans = self.loan_engine.process_month(
            customer=customer,
            loans=loans,
            transactions=transactions,
            period=period,
        )

        # ----------------------------
        # Compute PNB
        # ----------------------------

        pnb = self.pnb_engine.compute(
            customer=customer,
            accounts=accounts,
            loans=updated_loans,
            transactions=transactions,
            id_date=int(period.strftime("%Y%m")),
            previous_cumulative=previous_pnb,
        )

        # ----------------------------
        # Evaluate churn
        # ----------------------------

        customer_state = self.customer_state_engine.evaluate(
            customer=customer,
            accounts=accounts,
            loans=updated_loans,
            transactions=transactions,
            pnb=pnb,
        )

        # ----------------------------
        # Monthly snapshot
        # ----------------------------

        return {
            "customer": customer,
            "accounts": accounts,
            "loans": updated_loans,
            "transactions": transactions,
            "pnb": pnb,
            "customer_state": customer_state,
        }