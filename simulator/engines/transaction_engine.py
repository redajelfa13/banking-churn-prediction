from datetime import datetime

from simulator.generators.transaction_generator import TransactionGenerator
from simulator.engines.calendar_engine import CalendarEngine


class TransactionEngine:
    """
    Simulates customer transactions over multiple months.
    """

    def __init__(self):
        self.calendar = CalendarEngine()
        self.generator = TransactionGenerator()

    def simulate(
        self,
        customer,
        accounts,
        merchant_pool,
        start_year=2025,
        start_month=1,
        months=12,
    ):

        all_transactions = []

        current_year = start_year
        current_month = start_month

        for _ in range(months):

            calendar_info = self.calendar.get_month_info(
                current_year,
                current_month,
            )

            monthly_transactions = self.generator.generate(
                customer=customer,
                accounts=accounts,
                merchant_pool=merchant_pool,
                year=current_year,
                month=current_month,
                calendar_info=calendar_info,
            )

            all_transactions.extend(monthly_transactions)

            current_month += 1

            if current_month > 12:
                current_month = 1
                current_year += 1

        return all_transactions