import random
from .base_exporter import BaseExporter
from simulator.utils.config_loader import load_config

_merchants_cfg = load_config("merchants.yaml")
_cities_cfg = load_config("cities.yaml")["cities"]
_city_names = [c["name"] for c in _cities_cfg]

# MCC eligible operations
MONETIQUE_OPERATIONS = {"CARD_PAYMENT", "ATM_WITHDRAWAL"}

# Moroccan merchant names by category for realism
MERCHANT_ACRONYMS = {
    "GROCERY_SUPERMARKET": ["MARJANE", "CARREFOUR", "BIM", "LABEL_VIE", "ACIMA"],
    "RESTAURANT": ["MCDONALDS", "PIZZA_HUT", "CAFE_RESTO", "SNACK_LOCAL"],
    "FAST_FOOD": ["MCDONALDS", "KFC", "PIZZA_HUT", "SUBWAY"],
    "FUEL_SERVICE_STATION": ["TOTAL", "AFRIQUIA", "SHELL", "ZASS"],
    "PHARMACY": ["PHARMAPRIX", "PHARMA_PLUS", "PHARMACIE_CENTRALE"],
    "CLOTHING_RETAIL": ["ZARA", "H&M", "DEFACTO", "LCWAIKIKI"],
    "ELECTRONICS": ["ELECTROPLANET", "BIOUGNACH", "COSMOS"],
    "TELECOM": ["MAROC_TELECOM", "ORANGE_MA", "INWI"],
    "UTILITIES": ["REDAL", "LYDEC", "AMENDIS", "RADEEJ"],
    "ECOMMERCE_GENERAL": ["JUMIA_MA", "AVITO_MA", "HMIZATE"],
    "TRAVEL_AIRLINE": ["RAM", "TRANSAVIA", "EASYJET"],
    "HOTEL": ["IBIS_MAROC", "HOTEL_FARAH", "KENZI"],
    "HEALTHCARE_MEDICAL": ["CLINIQUE_ATLAS", "POLYCLINIQUE", "CABINET_MEDICAL"],
    "INSURANCE": ["WAFA_ASSURANCE", "ALLIANZ_MA", "SAHAM_ASSURANCE"],
    "HOME_IMPROVEMENT": ["BRICOMA", "KITEA", "ASWAK_ASSALAM"],
    "AUTO_REPAIR": ["GARAGE_AUTO", "SPEEDY_MA", "NORAUTO"],
    "ENTERTAINMENT": ["MEGARAMA", "PATHÉ_MAROC", "BOWLING_CASA"],
    "HAIR_BEAUTY": ["SALON_COIFF", "BEAUTY_CENTER", "HAMMAM_ROYAL"],
    "EDUCATION": ["UNIVERSITE_PRIVEE", "COURS_SUP", "CENTRE_FORMATION"],
    "HIGH_RISK_GENERIC": ["CASINO_JEU", "BETTING_SHOP"],
}


def _terminal_id():
    return f"TPE{random.randint(10000, 99999)}"


def _processing_code(operation):
    if operation == "ATM_WITHDRAWAL":
        return "01"   # cash withdrawal
    return "00"       # purchase


def _origine_code(operation, customer_agency, merchant_city):
    if operation == "ATM_WITHDRAWAL":
        return random.choices(["ON_US", "CONFRERE"], weights=[0.6, 0.4], k=1)[0]
    return "POS"


def _merchant_country(customer):
    if customer.country_of_residence != "Morocco":
        return random.choices(
            ["Morocco", customer.country_of_residence],
            weights=[0.4, 0.6],
            k=1,
        )[0]
    return "Morocco"


class MonetiquExporter:
    def __init__(self, transactions, customers):
        self.transactions = transactions
        self.customer_map = {c.customer_id: c for c in customers}

    def to_dataframe(self):
        import pandas as pd
        return pd.DataFrame(self.transform())

    def transform(self):
        rows = []

        ref_counter = 1

        try:
            import pandas as pd
            from pathlib import Path

            existing = Path("data/transactions_monetique.csv")

            if existing.exists():
                old_df = pd.read_csv(
                    existing,
                    usecols=["MICRO_REF_NUM"],
                )

                old_refs = (
                    old_df["MICRO_REF_NUM"]
                    .str.replace("REF", "", regex=False)
                    .astype(int)
                )

                ref_counter = old_refs.max() + 1

        except Exception:
            ref_counter = 1

        for tx in self.transactions:
            if tx.operation not in MONETIQUE_OPERATIONS:
                continue

            customer = self.customer_map.get(tx.customer_id)
            if not customer:
                continue
            
            



            rows.append({
                "ID_CLIENT": tx.customer_id,
                "MICRO_REF_NUM": f"REF{ref_counter:012d}",
                "TERMINAL_ID": _terminal_id() if tx.operation == "CARD_PAYMENT" else f"GAB{random.randint(1000,9999)}",
                "MERCHANT_ACRONYM": tx.merchant_acronym if tx.merchant_acronym else "GAB_BANQUE",
                "MERCHANT_CITY": tx.merchant_city if tx.merchant_city else customer.domicile_city,
                "MERCHANT_COUNTRY": tx.merchant_country if tx.merchant_country else _merchant_country(customer),
                "MCC": tx.merchant_mcc if tx.merchant_mcc else "0000",
                "ORIGINE_CODE": _origine_code(
                    tx.operation,
                    customer.agency_id,
                    tx.merchant_city if tx.merchant_city else customer.domicile_city,
                ),
                "TRANSACTION_CODE": f"TC{random.randint(100,999)}",
                "TRANSACTION_DATE": f"{tx.booking_date} {random.randint(8,21):02d}:{random.randint(0,59):02d}:{random.randint(0,59):02d}",
                "BILLING_AMOUNT_MAD": tx.amount,
            })
            ref_counter += 1

        return rows
