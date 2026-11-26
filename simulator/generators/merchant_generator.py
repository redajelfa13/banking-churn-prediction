import random

from simulator.core.merchant import Merchant

from simulator.utils.config_loader import load_config
from simulator.utils.id_generator import (
    generate_terminal_id,
    generate_merchant_id,
)

merchant_cfg = load_config("merchants.yaml")
cities_cfg = load_config("cities.yaml")

MERCHANT_CATEGORIES = merchant_cfg["merchant_categories"]
CITIES = cities_cfg["cities"]


class MerchantGenerator:
    """
    Generates a realistic pool of merchants distributed across Morocco.
    """

    

    def generate_pool(self):

        merchants = []

        for city in CITIES:

            city_name = city["name"]

            for category_name, category in MERCHANT_CATEGORIES.items():

                # Number of merchants depends on city size
                count = max(
                    1,
                    int(city["weight"] / 2)
                )

                for i in range(count):

                    merchant = Merchant(

                        merchant_id=generate_merchant_id(),

                        merchant_name=f"{category_name.title().replace('_',' ')} {city_name} {i+1}",

                        merchant_acronym=category_name[:12],

                        merchant_category=category_name,

                        mcc=category["mcc"],

                        city=city_name,

                        country="Morocco",

                        terminal_id=generate_terminal_id(),

                        risk_tier=category["risk_tier"],

                        average_ticket=category["avg_ticket_mad"],

                        active=True

                    )

                    merchants.append(merchant)

        random.shuffle(merchants)

        return merchants