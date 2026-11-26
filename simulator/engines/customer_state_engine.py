from collections import defaultdict

from simulator.core.enums import CustomerStatus


class CustomerStateEngine:
    def __init__(self):
        pass

    def evaluate(self, customer, accounts, loans, transactions, pnb):

        monthly_activity = defaultdict(int)

        for tx in transactions:
            month = tx.booking_date.month

            if 7 <= month <= 12:
                monthly_activity[month] += 1

        inactive = self._has_three_consecutive_inactive_months(
            monthly_activity
        )

        if inactive:
            customer.is_inactive = True
            status = CustomerStatus.CHURNED
            score = 0.80

        else:
            customer.is_inactive = False
            status = CustomerStatus.ACTIVE
            score = 0.10

        return {
            "customer_id": customer.customer_id,
            "status": status,
            "state_score": score,
            "is_inactive": inactive,
        }

    def _has_three_consecutive_inactive_months(self, monthly_activity):

        months = [
            monthly_activity.get(month, 0)
            for month in range(7, 13)
        ]

        for i in range(len(months) - 2):
            if (
                months[i] == 0
                and months[i + 1] == 0
                and months[i + 2] == 0
            ):
                return True

        return False
