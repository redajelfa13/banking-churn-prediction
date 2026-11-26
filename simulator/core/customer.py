from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Customer:
    # Primary identifiers
    customer_id: str
    persona: str

    # Demographics
    age: int
    gender: str
    birth_date: date
    nationality: str

    # Geography
    domicile_city: str
    domicile_postal_code: str

    courrier_city: str
    courrier_postal_code: str

    fiscal_city: str
    fiscal_postal_code: str

    agency_id: str

    # Professional
    profession: str
    sector: str
    segment: str

    # Financial
    monthly_income: float
    annual_turnover: float = 0.0
    company_capital: float = 0.0

    # Family
    marital_status: str = "Single"
    children: int = 0

    # Flags
    is_mre: bool = False
    is_pme: bool = False
    is_ppe: bool = False
    owns_house: bool = False
    is_inactive: bool = False
    base_churn_probability: float = 0.05
    relationship_years: float = 0.0

    # Behaviour simulation
    behavior_profile: str = "ACTIVE"
    churn_start_month: int = 0
    becomes_fully_inactive: bool = False

    # Residence
    country_of_residence: str = "Morocco"

    # Dates
    opening_date: Optional[date] = None
    company_creation_date: Optional[date] = None
