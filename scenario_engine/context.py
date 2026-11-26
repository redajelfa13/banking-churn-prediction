from dataclasses import dataclass


@dataclass
class ScenarioContext:
    """
    Shared data container used by churn scenarios.
    """

    customers: object
    transactions: object = None
    accounts: object = None
    loans: object = None
    pnb: object = None
