from datetime import date, timedelta
import random

from simulator.core.customer import Customer
from simulator.utils.config_loader import load_config
from simulator.utils.id_generator import generate_customer_id
from simulator.utils.random_utils import weighted_choice


class CustomerGenerator:
    def __init__(self):
        self.personas = load_config("personas.yaml")["personas"]
        self.cities = load_config("cities.yaml")
        self.professions_data = load_config("professions.yaml")["professions"]

    def choose_persona(self):
        names = list(self.personas.keys())
        weights = [self.personas[p]["weight"] for p in names]
        return random.choices(names, weights=weights, k=1)[0]

    def choose_city(self):
        cities = self.cities["cities"]
        weights = [city["weight"] for city in cities]
        return random.choices(cities, weights=weights, k=1)[0]

    def choose_profession(self, persona: str):
        persona_professions = self.professions_data[persona]["professions"]
        weights = [p["weight"] for p in persona_professions]
        return random.choices(persona_professions, weights=weights, k=1)[0]

    def generate_income(self, profession: dict):
        salary = profession["salary"]

        if salary["distribution"] == "lognormal":
            mean = salary["mean_mad"]
            std = salary["std_mad"]
            value = random.lognormvariate(
                mu=0,
                sigma=max(std / mean, 0.01),
            ) * mean
        else:
            value = random.gauss(
                salary["mean_mad"],
                salary["std_mad"],
            )

        return round(
            min(
                max(value, salary["min_mad"]),
                salary["max_mad"],
            ),
            2,
        )

    MRE_COUNTRIES = {
        "Spain": 0.30,
        "France": 0.27,
        "Italy": 0.12,
        "Netherlands": 0.09,
        "Belgium": 0.06,
        "Israel": 0.05,
        "Germany": 0.03,
        "United States": 0.03,
        "Canada": 0.02,
        "United Arab Emirates": 0.01,
    }

    def choose_country_of_residence(self, persona: str):
        if persona != "MOROCCAN_RESIDENT_ABROAD":
            return "Morocco"

        return weighted_choice(self.MRE_COUNTRIES)

    def generate_customer(self):

        persona = self.choose_persona()
        cfg = self.personas[persona]

        age = random.randint(
            cfg["demographics"]["age"]["min"],
            cfg["demographics"]["age"]["max"],
        )

        today = date(2025, 1, 1)

        birth_date = today - timedelta(
        days=age * 365 
        )

        city = self.choose_city()

        courrier_city = city
        fiscal_city = city

        # Around 15% receive mail somewhere else
        if random.random() < 0.15:
            while True:
                courrier_city = self.choose_city()
                if courrier_city["name"] != city["name"]:
                    break

        # Around 5% have a different fiscal address
        if random.random() < 0.05:
            while True:
                fiscal_city = self.choose_city()
                if fiscal_city["name"] != city["name"]:
                    break

        profession = self.choose_profession(persona)
        income = self.generate_income(profession)

        marital_status = self.choose_marital_status(
            age,
            profession,
            cfg,
        )

        children = self.generate_children(marital_status, cfg)

        nationality = weighted_choice(
            cfg["nationality"]
        )

        # Banking rule:
        # Standard retail customer cannot open an account before age 18.

        MIN_ACCOUNT_OPENING_AGE = 18

        max_relationship = min(
            15.0,
            max(
                0.5,
                age - MIN_ACCOUNT_OPENING_AGE,
            ),
        )

        minimum_opening_date = birth_date + timedelta(
            days=int(18 * 365.25)+2
        )

        random_days = random.randint(
            int(0.5 * 365.25),
            int(max_relationship * 365.25),
        )

        opening_date = today - timedelta(
            days=random_days
        )

        if opening_date < minimum_opening_date:
            opening_date = minimum_opening_date

        relationship_years = round(
            (today - opening_date).days / 365.25,
            2,
        )

        company_creation_date = None

        is_pme = (
            random.random()
            < cfg["flags"]["pme_probability"]
        )

        if is_pme or persona == "MERCHANT":

            years_before_bank = random.uniform(
                0.5,
                10,
            )

            candidate_creation_date = (
                opening_date
                - timedelta(
                    days=int(
                        years_before_bank * 365.25
                    )
                )
            )

            try:
                minimum_creation_date = birth_date.replace(
                    year=birth_date.year + 18
                )
            except ValueError:
                # Handle Feb. 29 -> Feb. 28 on non-leap years
                minimum_creation_date = birth_date.replace(
                    year=birth_date.year + 18,
                    day=28,
                )

            company_creation_date = max(
                candidate_creation_date,
                minimum_creation_date,
            )

        base_churn_prob = cfg["behavior"]["churn_probability"]

        # Scale persona churn probability to reach the target dataset churn rate.
        TARGET_CHURN_MULTIPLIER = 4.0
        scenario_probability = min(
            0.95,
            base_churn_prob * TARGET_CHURN_MULTIPLIER,
        )

        churn_start_month = 0
        becomes_fully_inactive = False

        if random.random() < scenario_probability:
            behavior_profile = random.choices(
                population=[
                    "SLOW_BLEEDER",
                    "SALARY_STOP",
                    "DIGITAL_ABANDONMENT",
                    "LIFE_CHANGE",
                ],
                weights=[0.40, 0.30, 0.20, 0.10],
                k=1,
            )[0]
            inactive_probability = {
                "SALARY_STOP": 0.70,
                "DIGITAL_ABANDONMENT": 0.30,
                "SLOW_BLEEDER": 0.10,
                "LIFE_CHANGE": 0.05,
            }[behavior_profile]

            becomes_fully_inactive = (
                random.random() < inactive_probability
            )

            churn_start_month = random.randint(7, 9)

        else:
            behavior_profile = "ACTIVE"

        customer = Customer(
            behavior_profile=behavior_profile,
            churn_start_month=churn_start_month,
            becomes_fully_inactive=becomes_fully_inactive,
            customer_id=generate_customer_id(),
            persona=persona,
            age=age,
            gender=weighted_choice(
                cfg["demographics"]["gender"]
            ),
            birth_date=birth_date,
            nationality=nationality,
            domicile_city=city["name"],
            domicile_postal_code=str(
                random.choice(city["postal_codes"])
            ),

            courrier_city=courrier_city["name"],
            courrier_postal_code=str(
                random.choice(courrier_city["postal_codes"])
            ),

            fiscal_city=fiscal_city["name"],
            fiscal_postal_code=str(
                random.choice(fiscal_city["postal_codes"])
            ),
            agency_id=random.choice(
                city["agencies"]
            ),
            country_of_residence=self.choose_country_of_residence(
                persona
            ),
            profession=profession["title"],
            sector=profession["sector"],
            segment=persona,
            monthly_income=income,
            marital_status=marital_status,
            children=children,
            is_mre=(persona == "MOROCCAN_RESIDENT_ABROAD"),
            is_pme=is_pme,
            is_ppe=(
                random.random()
                < cfg["flags"]["ppe_probability"]
            ),
            owns_house=(
                random.random()
                < cfg["flags"]["owns_house_probability"]
            ),
            base_churn_probability=base_churn_prob,
            relationship_years=relationship_years,
            opening_date=opening_date,
            company_creation_date=company_creation_date,
        )

        return customer

    def generate(self, n: int):
        return [
            self.generate_customer()
            for _ in range(n)
        ]

    def choose_marital_status(self, age: int, profession: dict, cfg: dict):
        title = profession["title"]

        if "etudiant" in title.lower():
            return "Single"

        if age < 21:
            return "Single"

        if age <= 25:
            status = random.choices(
                ["Single", "Married"],
                weights=[0.90, 0.10],
                k=1,
            )[0]


            return status

        if age <= 35:
            return random.choices(
                ["Single", "Married"],
                weights=[0.45, 0.55],
                k=1,
            )[0]

        if age <= 60:
            return weighted_choice(cfg["family"]["marital_status"])

        return random.choices(
            ["Married", "Widowed", "Divorced"],
            weights=[0.65, 0.20, 0.15],
            k=1,
        )[0]



    def generate_children(self, marital_status: str, cfg: dict) -> int:
        """
        Children count correlated with marital status.
        Single clients: always 0 (Moroccan banking norm).
        Divorced: rarely have children declared (0-1).
        Married/Widowed: normal distribution from persona config.
        """
        if marital_status == 'Single':
            return 0
        if marital_status == 'Divorced':
            return random.choices([0, 1, 2], weights=[0.70, 0.20, 0.10], k=1)[0]
        # Married or Widowed — use persona config range
        return random.randint(
            cfg['family']['children']['min'],
            cfg['family']['children']['max'],
        )

def generate_customers(n=1000):
    return CustomerGenerator().generate(n)


if __name__ == "__main__":
    print(CustomerGenerator().generate_customer())
