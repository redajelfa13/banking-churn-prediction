import random
from datetime import timedelta

from simulator.config.constants import SIMULATION_REFERENCE_DATE
from simulator.core.account import Account
from simulator.core.customer import Customer
from simulator.utils.config_loader import load_config
from simulator.utils.id_generator import generate_account_id


class AccountGenerator:
    def __init__(self):
        data = load_config("products.yaml")
        self.products = data["products"]
        self.default_assignment = data["default_account_assignment"]

    def _eligible_products(self, persona: str, category: str = None, primary_only: bool = False):
        results = []
        for code, prod in self.products.items():
            if persona not in prod.get("eligible_personas", []):
                continue
            if category and prod.get("category") != category:
                continue
            if primary_only and not prod.get("is_primary_account", False):
                continue
            results.append((code, prod))
        return results

    def _random_opening_date(self):
        days_back = random.randint(30, 15 * 365)
        return SIMULATION_REFERENCE_DATE - timedelta(days=days_back)

    def generate_primary_account(self, customer: Customer) -> Account:
        eligible = self._eligible_products(customer.persona, primary_only=True)
        if not eligible:
            eligible = self._eligible_products(customer.persona, category="transactional")

        code, prod = random.choice(eligible)

        return Account(
            account_id=generate_account_id(),
            customer_id=customer.customer_id,
            product_code=code,
            product_label=prod["label"],
            is_primary=True,
            is_active=True,
            agency_id=customer.agency_id,
            currency="MAD",
            opening_date=customer.opening_date,
            initial_deposit_mad=prod.get("opening_deposit_mad", 0),
        )

    def generate_secondary_account(self, customer: Customer) -> Account:
        eligible = self._eligible_products(customer.persona, category="savings")
        if not eligible:
            return None

        code, prod = random.choice(eligible)

        account = Account(
            account_id=generate_account_id(),
            customer_id=customer.customer_id,
            product_code=code,
            product_label=prod["label"],
            is_primary=False,
            is_active=True,
            agency_id=customer.agency_id,
            currency="MAD",
            opening_date=customer.opening_date,
            initial_deposit_mad=prod.get(
                "opening_deposit_mad",
                prod.get("minimum_deposit_mad", 0),
            ),
        )

        if code == "DEPOT_A_TERME":
            account.term_months = random.choice(prod["durations_months"])
            account.interest_rate_annual = prod["interest_rate_by_duration"][account.term_months]
        elif code == "COMPTE_SUR_CARNET":
            account.interest_rate_annual = prod["interest_rate_annual"]

        return account

    def generate_accounts_for_customer(self, customer: Customer) -> list:
        accounts = [self.generate_primary_account(customer)]

        prob = self.default_assignment["secondary_savings_probability"].get(
            customer.persona,
            0.0,
        )

        if random.random() < prob:
            secondary = self.generate_secondary_account(customer)
            if secondary:
                accounts.append(secondary)

        return accounts

    def generate(self, customers):
        all_accounts = []

        for customer in customers:
            all_accounts.extend(
                self.generate_accounts_for_customer(customer)
            )

        return all_accounts


def generate_accounts(customers):
    return AccountGenerator().generate(customers)


if __name__ == "__main__":
    from simulator.generators.customer_generator import CustomerGenerator

    cg = CustomerGenerator()
    ag = AccountGenerator()

    customer = cg.generate_customer()
    accounts = ag.generate_accounts_for_customer(customer)

    for account in accounts:
        print(account)
