from enum import Enum


class CustomerStatus(Enum):
    ACTIVE = "ACTIVE"
    AT_RISK = "AT_RISK"
    CHURNED = "CHURNED"
