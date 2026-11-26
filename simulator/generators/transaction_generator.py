from datetime import timedelta, datetime
import random
from simulator.core.transaction import Transaction
from simulator.utils.id_generator import generate_transaction_id
from simulator.utils.config_loader import load_config

_merchants_full_cfg = load_config("merchants.yaml")
_calendar_cfg = load_config("calendar.yaml")["calendar"]

def _parse_date(date_str: str):
    return datetime.strptime(date_str, "%Y-%m-%d").date()

merchants_cfg = _merchants_full_cfg
_persona_affinity = _merchants_full_cfg.get("persona_merchant_affinity", {})

# Categories eligible for automated prelevement / direct debit billing rules
DIRECT_DEBIT_MERCHANTS = {"TELECOM"}
DEFAULT_OPERATION_WEIGHTS = {"ATM_WITHDRAWAL": 0.30, "CARD_PAYMENT": 0.40, "DIRECT_DEBIT": 0.15, "BANK_TRANSFER": 0.15}

# Industry vertical default properties used to compute dynamic financial limits
CATEGORY_METADATA = {
    "GROCERY": {"frequency_weight": 2.5, "avg_ticket_mad": 250, "mcc": "5411"},
    "RESTAURANTS_CAFES": {"frequency_weight": 2.0, "avg_ticket_mad": 120, "mcc": "5812"},
    "APPAREL": {"frequency_weight": 1.2, "avg_ticket_mad": 450, "mcc": "5651"},
    "FUEL": {"frequency_weight": 1.8, "avg_ticket_mad": 200, "mcc": "5541"},
    "ELECTRONICS": {"frequency_weight": 0.4, "avg_ticket_mad": 1200, "mcc": "5732"},
    "HOME_FURNITURE": {"frequency_weight": 0.3, "avg_ticket_mad": 800, "mcc": "5712"},
    "SPORTS": {"frequency_weight": 0.5, "avg_ticket_mad": 350, "mcc": "5941"},
    "TOYS": {"frequency_weight": 0.4, "avg_ticket_mad": 250, "mcc": "5945"},
    "TELECOM": {"frequency_weight": 1.0, "avg_ticket_mad": 150, "mcc": "4814"},
    "AUTOMOTIVE": {"frequency_weight": 0.3, "avg_ticket_mad": 600, "mcc": "5533"},
    "DIY": {"frequency_weight": 0.5, "avg_ticket_mad": 300, "mcc": "5200"},
    "JEWELRY": {"frequency_weight": 0.1, "avg_ticket_mad": 1500, "mcc": "5944"},
    "HOTELS": {"frequency_weight": 0.2, "avg_ticket_mad": 900, "mcc": "7011"}
}

# Operation type weights per persona — reflects digital adoption
PERSONA_OPERATION_WEIGHTS = {
    "MASS_MARKET":              {"ATM_WITHDRAWAL": 0.40, "CARD_PAYMENT": 0.30, "DIRECT_DEBIT": 0.15, "BANK_TRANSFER": 0.15},
    "PRIVATE_EMPLOYEE":         {"ATM_WITHDRAWAL": 0.15, "CARD_PAYMENT": 0.50, "DIRECT_DEBIT": 0.20, "BANK_TRANSFER": 0.15},
    "PUBLIC_EMPLOYEE":          {"ATM_WITHDRAWAL": 0.20, "CARD_PAYMENT": 0.40, "DIRECT_DEBIT": 0.25, "BANK_TRANSFER": 0.15},
    "MERCHANT":                 {"ATM_WITHDRAWAL": 0.35, "CARD_PAYMENT": 0.30, "DIRECT_DEBIT": 0.10, "BANK_TRANSFER": 0.25},
    "MOROCCAN_RESIDENT_ABROAD": {"ATM_WITHDRAWAL": 0.10, "CARD_PAYMENT": 0.50, "DIRECT_DEBIT": 0.20, "BANK_TRANSFER": 0.20},
    "RETIREE":                  {"ATM_WITHDRAWAL": 0.50, "CARD_PAYMENT": 0.20, "DIRECT_DEBIT": 0.20, "BANK_TRANSFER": 0.10},
    "YOUNG_PROFESSIONAL":       {"ATM_WITHDRAWAL": 0.10, "CARD_PAYMENT": 0.60, "DIRECT_DEBIT": 0.15, "BANK_TRANSFER": 0.15},
    "FEMME_FOYER":              {"ATM_WITHDRAWAL": 0.45, "CARD_PAYMENT": 0.25, "DIRECT_DEBIT": 0.20, "BANK_TRANSFER": 0.10},
    "ETUDIANT":                 {"ATM_WITHDRAWAL": 0.30, "CARD_PAYMENT": 0.45, "DIRECT_DEBIT": 0.10, "BANK_TRANSFER": 0.15},
}
# Baseline monthly transaction volume by persona.
# Values represent an average customer before profession adjustments.
PERSONA_MONTHLY_TX = {
    "ETUDIANT": 12,
    "FEMME_FOYER": 15,
    "RETIREE": 16,
    "MASS_MARKET": 20,
    "PUBLIC_EMPLOYEE": 22,
    "PRIVATE_EMPLOYEE": 24,
    "YOUNG_PROFESSIONAL": 28,
    "MERCHANT": 40,
    "MOROCCAN_RESIDENT_ABROAD": 18,
}

# Profession-specific adjustments.
# Added to the persona baseline.
PROFESSION_MONTHLY_TX_ADJUSTMENT = {
    "Ingénieur": 8,
    "Logiciel": 8,
    "Développeur": 8,
    "Médecin": 6,
    "Architecte": 5,
    "Comptable": 4,
    "Enseignant": 1,
    "Téléconseiller": 2,
    "Conseiller Clientèle": 2,
    "Épicier": 18,
    "Marchand": 15,
    "Livreur": 10,
    "Taxi": 8,
    "Chauffeur": 8,
    "Caissier": 2,
    "Étudiant": -2,
    "Etudiant": -2,
    "Retraité": -4,
    "Femme au Foyer": -5,
}


def _pick_operation(persona):
    weights = PERSONA_OPERATION_WEIGHTS.get(persona, DEFAULT_OPERATION_WEIGHTS)
    ops = list(weights.keys())
    wts = list(weights.values())
    return random.choices(ops, weights=wts, k=1)[0]

def _pick_operation_from_scenario(scenario):
    weights = {
        "ATM_WITHDRAWAL": scenario["atm_prob"],
        "CARD_PAYMENT": scenario["card_prob"],
        "DIRECT_DEBIT": scenario["direct_debit_prob"],
        "BANK_TRANSFER": scenario["transfer_prob"],
    }

    operations = list(weights.keys())
    probabilities = list(weights.values())

    return random.choices(
        operations,
        weights=probabilities,
        k=1,
    )[0]

def _weighted_merchants(persona, event="NORMAL", eligible=None):
    """
    Selects an active industry vertical based on user lifestyle, affinity modifiers,
    and regional Moroccan commercial calendar seasonality profiles.
    """
    affinity = _persona_affinity.get(persona, {})

    seasonal = {
        "RAMADAN": {
            "GROCERY": 1.8,
            "RESTAURANTS_CAFES": 1.4,
            "HOTELS": 0.40,
        },
        "EID_FITR": {
            "GROCERY": 1.6,
            "APPAREL": 2.0,
            "RESTAURANTS_CAFES": 1.6,
        },
        "EID_ADHA": {
            "GROCERY": 2.2,
            "RESTAURANTS_CAFES": 1.2,
        },
        "SUMMER": {
            "HOTELS": 2.0,
            "FUEL": 1.5,
        },
        "BACK_TO_SCHOOL": {
            "APPAREL": 1.8,
        },
        "YEAR_END": {
            "ELECTRONICS": 2.0,
        },
    }

    event_weights = seasonal.get(event, {})
    categories = []
    weights = []

    for cat_name, meta in CATEGORY_METADATA.items():
        if eligible and cat_name not in eligible:
            continue
        if cat_name not in merchants_cfg:
            continue
            
        weight = meta["frequency_weight"]
        weight *= affinity.get(cat_name, 1.0)
        weight *= event_weights.get(cat_name, 1.0)
        categories.append(cat_name)
        weights.append(weight)

    if not categories:
        return None
    return random.choices(categories, weights=weights, k=1)[0]

def _pick_brand(customer, category):
    brand_pool = merchants_cfg.get(category, [])

    valid_brands = [
        b
        for b in brand_pool
        if b.get("allowed_cities") == "NATIONWIDE"
        or customer.domicile_city in b.get("allowed_cities", [])
    ]

    if not valid_brands:
        valid_brands = (
            [b for b in brand_pool if b.get("allowed_cities") == "NATIONWIDE"]
            or brand_pool
        )

    brand = random.choices(
        valid_brands,
        weights=[b.get("market_share_weight", 1) for b in valid_brands],
        k=1,
    )[0]

    if brand.get("allowed_cities") == "NATIONWIDE":
        merchant_city = customer.domicile_city
    else:
        merchant_city = random.choice(brand["allowed_cities"])

    return {
    "name": brand["full_name"].strip(),
    "city": merchant_city,
    "country": "Morocco",
}
def _generate_amount(avg_ticket_mad, income_multiplier=1.0):
    avg = avg_ticket_mad * min(income_multiplier, 3.0)
    return round(max(10, random.gauss(avg, avg * 0.35)), 2)


def _months_between(start_date, end_date):
    months = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month) + 1
    return max(1, months)


def _calendar_event(current_date):
    year = current_date.year
    ramadan = _calendar_cfg.get(f"ramadan_{year}")
    if ramadan:
        start = _parse_date(ramadan["start_date"])
        end = _parse_date(ramadan["end_date"])

        if start <= current_date <= end:
            return "RAMADAN"

        spike = ramadan["effects"]["spending_spike_days_before_eid"]
        if end < current_date <= end + timedelta(days=spike):
            return "EID_FITR"

    if current_date.month == 6 and current_date.day in (6, 7):
        return "EID_ADHA"

    if (current_date.month, current_date.day) >= (7, 1) and \
       (current_date.month, current_date.day) <= (8, 31):
        return "SUMMER"

    if (current_date.month, current_date.day) >= (8, 15) and \
       (current_date.month, current_date.day) <= (9, 15):
        return "BACK_TO_SCHOOL"

    if current_date.month == 12:
        return "YEAR_END"

    return "NORMAL"


def _monthly_transaction_multiplier(current_date):
    event = _calendar_event(current_date)
    return {
        "NORMAL": 1.00,
        "RAMADAN": 1.00,
        "EID_FITR": 1.00,
        "EID_ADHA": 1.00,
        "SUMMER": 0.85,
        "BACK_TO_SCHOOL": 1.00,
        "YEAR_END": 1.15,
    }[event]

def _scenario_multipliers(customer, current_month):
    scenario = customer.behavior_profile
    start = customer.churn_start_month

    if scenario == "ACTIVE" or current_month < start:
        return {
            "tx_multiplier": 1.0,
            "salary_arrives": True,
            "salary_amount_multiplier": 1.0,
            "card_prob": 0.45,
            "atm_prob": 0.30,
            "direct_debit_prob": 0.15,
            "transfer_prob": 0.10,
        }

    m = current_month - start + 1

    if scenario == "SLOW_BLEEDER":

        # Phase 1: Slight deterioration
        if m <= 2:
            return {
                "tx_multiplier": 0.90,
                "salary_arrives": True,
                "salary_amount_multiplier": 0.95,
                "card_prob": 0.42,
                "atm_prob": 0.32,
                "direct_debit_prob": 0.16,
                "transfer_prob": 0.10,
            }

        # Phase 2: Noticeable disengagement
        if m <= 4:
            return {
                "tx_multiplier": 0.70,
                "salary_arrives": True,
                "salary_amount_multiplier": 0.85,
                "card_prob": 0.30,
                "atm_prob": 0.45,
                "direct_debit_prob": 0.18,
                "transfer_prob": 0.12,
            }

        # Phase 3: Living off remaining cash
        if m <= 6:
            return {
                "tx_multiplier": 0.65,
                "salary_arrives": True,
                "salary_amount_multiplier": 0.70,
                "card_prob": 0.18,
                "atm_prob": 0.58,
                "direct_debit_prob": 0.17,
                "transfer_prob": 0.17,
            }

        # Phase 4: Almost inactive
        # Phase 4: Strong disengagement but still active
        return {
    "tx_multiplier": 0.00,
    "salary_arrives": False,
    "salary_amount_multiplier": 0.00,
    "card_prob": 0.15,
    "atm_prob": 0.55,
    "direct_debit_prob": 0.15,
    "transfer_prob": 0.15,
}

    if scenario == "SALARY_STOP":
        return {
            "tx_multiplier": max(0.45, 1.0 - m * 0.10),
            "salary_arrives": False,
            "salary_amount_multiplier": 1.0,
            "card_prob": max(0.05, 0.45 - m * 0.12),
            "atm_prob": 0.40,
            "direct_debit_prob": 0.05,
            "transfer_prob": 0.05,
        }

    if scenario == "DIGITAL_ABANDONMENT":

    # Phase 1: Stops using digital channels
        if m <= 2:
            return {
            "tx_multiplier": 0.60,
            "salary_arrives": True,
            "salary_amount_multiplier": 0.90,
            "card_prob": 0.15,
            "atm_prob": 0.60,
            "direct_debit_prob": 0.08,
            "transfer_prob": 0.17,
        }

    # Phase 2: Rare banking activity
        if m <= 5:
            return {
            "tx_multiplier": 0.35,
            "salary_arrives": True,
            "salary_amount_multiplier": 0.75,
            "card_prob": 0.05,
            "atm_prob": 0.75,
            "direct_debit_prob": 0.03,
            "transfer_prob": 0.17,
        }

    # Phase 3: Almost abandoned account
        return {
        "tx_multiplier": 0.15,
        "salary_arrives": True,
        "salary_amount_multiplier": 0.55,
        "card_prob": 0.01,
        "atm_prob": 0.85,
        "direct_debit_prob": 0.01,
        "transfer_prob": 0.13,
        }

    if scenario == "LIFE_CHANGE":

    # Phase 1: First impact
        if m <= 2:
            return {
            "tx_multiplier": 0.80,
            "salary_arrives": True,
            "salary_amount_multiplier": 0.85,
            "card_prob": 0.25,
            "atm_prob": 0.40,
            "direct_debit_prob": 0.15,
            "transfer_prob": 0.20,
        }

    # Phase 2: Financial pressure
        if m <= 5:
            return {
            "tx_multiplier": 0.55,
            "salary_arrives": True,
            "salary_amount_multiplier": 0.60,
            "card_prob": 0.15,
            "atm_prob": 0.50,
            "direct_debit_prob": 0.10,
            "transfer_prob": 0.25,
        }

    # Phase 3: Almost inactive
        return {
        "tx_multiplier": 0.30,
        "salary_arrives": False,
        "salary_amount_multiplier": 0.0,
        "card_prob": 0.05,
        "atm_prob": 0.55,
        "direct_debit_prob": 0.05,
        "transfer_prob": 0.35,
    }
def generate_transactions(
    customer,
    account,
    start_date,
    end_date,
    avg_tx_per_month=15,
):
    transactions = []

    effective_start = start_date

    if account.opening_date and account.opening_date > start_date:
        effective_start = account.opening_date

    current = effective_start
    n_months = _months_between(effective_start, end_date)
    income_multiplier = customer.monthly_income / 5000
    base_tx = PERSONA_MONTHLY_TX.get(customer.persona, avg_tx_per_month)

    for keyword, adjustment in PROFESSION_MONTHLY_TX_ADJUSTMENT.items():
        if keyword.lower() in customer.profession.lower():
            base_tx += adjustment    

    base_tx = max(6, min(base_tx, 70))
    disposable_wallet = account.initial_deposit_mad or 200.0
    for month_idx in range(n_months):

        month_number = month_idx + 1
        scenario = _scenario_multipliers(customer, month_number)
        scenario_multiplier = scenario["tx_multiplier"]
        if scenario["salary_arrives"]:
            
            salary_day = random.randint(26, 28)
            salary_date = current.replace(day=min(salary_day, 28))
            salary_amount = round(
                customer.monthly_income
                * scenario["salary_amount_multiplier"]
                * random.uniform(0.97, 1.03),
                2,
            )
            disposable_wallet += salary_amount

            transactions.append(Transaction(
                transaction_id=generate_transaction_id(),
                customer_id=customer.customer_id,
                account_id=account.account_id,
                agency_id=account.agency_id,
                currency=account.currency,
                booking_date=salary_date,
                value_date=salary_date,
                date_id=int(salary_date.strftime("%Y%m%d")),
                amount=salary_amount,
                direction="C",
                merchant_category=None,
                merchant_label="Virement Salaire",
                merchant_mcc=None,
                operation="SALARY",
                status="BOOKED",
            ))

        # --- Regular spending transactions ---
        vol_multiplier = (
            _monthly_transaction_multiplier(current)
            * scenario_multiplier
        )

        generated_tx = int(
            random.gauss(
                base_tx * vol_multiplier,
                max(1, base_tx * 0.08),
            )
        )

        if customer.becomes_fully_inactive:

            if month_number >= customer.churn_start_month:
                n_tx = 0
            else:
                n_tx = max(1, generated_tx)

        else:
            n_tx = max(1, generated_tx)
        for _ in range(n_tx):
            tx_date = current + timedelta(days=random.randint(0, 27))
            if tx_date > end_date:
                tx_date = end_date

            event = _calendar_event(tx_date)
            operation = _pick_operation_from_scenario(scenario)

            max_debit_allowed = max(20.0, disposable_wallet * 0.22)

            if operation == "ATM_WITHDRAWAL":
                amount = round(random.choice([100, 200, 300, 500, 700, 1000]) * random.uniform(0.8, 1.2), 2)
                
                if event == "RAMADAN":
                    amount *= 1.40
                elif event == "EID_ADHA":
                    amount *= 1.80
                elif event == "EID_FITR":
                    amount *= 2.20

                amount = round(min(amount, max_debit_allowed), 2)
                disposable_wallet = max(0.0, disposable_wallet - amount)

                transactions.append(Transaction(
                    transaction_id=generate_transaction_id(),
                    customer_id=customer.customer_id,
                    account_id=account.account_id,
                    agency_id=account.agency_id,
                    currency=account.currency,
                    booking_date=tx_date,
                    value_date=tx_date,
                    date_id=int(tx_date.strftime("%Y%m%d")),
                    amount=amount,
                    direction="D",
                    merchant_category=None,
                    merchant_label="Retrait DAB",
                    merchant_mcc=None,
                    operation="ATM_WITHDRAWAL",
                    status="BOOKED",
                ))

            elif operation == "BANK_TRANSFER":

                if (
                    customer.behavior_profile == "DIGITAL_ABANDONMENT"
                    and month_number >= customer.churn_start_month
                ):
                    amount = round(
                        random.uniform(
                            customer.monthly_income * 0.25,
                            customer.monthly_income * 0.60,
                        ),
                        2,
                    )
                    direction = random.choices(
                        ["C", "D"],
                        weights=[0.05, 0.95],
                        k=1,
                    )[0]
                else:
                    amount = round(
                        random.uniform(500, customer.monthly_income * 0.15),
                        2,
                    )
                    direction = random.choices(
                        ["C", "D"],
                        weights=[0.25, 0.75],
                        k=1,
                    )[0]

                if direction == "D":
                    amount = round(min(amount, max_debit_allowed), 2)
                    disposable_wallet = max(0.0, disposable_wallet - amount)
                else:
                    disposable_wallet += amount

                transactions.append(Transaction(
                    transaction_id=generate_transaction_id(),
                    customer_id=customer.customer_id,
                    account_id=account.account_id,
                    agency_id=account.agency_id,
                    currency=account.currency,
                    booking_date=tx_date,
                    value_date=tx_date,
                    date_id=int(tx_date.strftime("%Y%m%d")),
                    amount=amount,
                    direction=direction,
                    merchant_category=None,
                    merchant_label="Virement Bancaire",
                    merchant_mcc=None,
                    operation="BANK_TRANSFER",
                    status="BOOKED",
                ))

            elif operation == "DIRECT_DEBIT":
                cat_name = _weighted_merchants(customer.persona, event=event, eligible=DIRECT_DEBIT_MERCHANTS)
                if cat_name is None:
                    continue
                
                merchant  = _pick_brand(customer, cat_name)
                meta = CATEGORY_METADATA[cat_name]
                
                amount = _generate_amount(meta["avg_ticket_mad"], income_multiplier)
                if event == "EID_FITR":
                    amount *= 2.20

                amount = round(min(amount, max_debit_allowed), 2)
                disposable_wallet = max(0.0, disposable_wallet - amount)

                transactions.append(Transaction(
                    transaction_id=generate_transaction_id(),
                    customer_id=customer.customer_id,
                    account_id=account.account_id,
                    agency_id=account.agency_id,
                    currency=account.currency,
                    booking_date=tx_date,
                    value_date=tx_date,
                    date_id=int(tx_date.strftime("%Y%m%d")),
                    amount=amount,
                    direction="D",
                    merchant_category=cat_name,
                    merchant_label=merchant["name"],
                    merchant_acronym=merchant["name"],
                    merchant_city=merchant["city"],
                    merchant_country=merchant["country"],
                    merchant_mcc=meta["mcc"],
                    operation="DIRECT_DEBIT",
                    status="BOOKED",
                ))

            else:  # CARD_PAYMENT
                # Progressive inactivity:
                # card payments disappear first.
                if customer.behavior_profile == "SLOW_BLEEDER":
                    if random.random() > scenario_multiplier:
                        continue
                cat_name = _weighted_merchants(customer.persona, event=event)
                if cat_name is None:
                    continue
            
                merchant = _pick_brand(customer, cat_name)
                meta = CATEGORY_METADATA[cat_name]
                
                amount = _generate_amount(meta["avg_ticket_mad"], income_multiplier)
                if event == "RAMADAN":
                    if cat_name == "GROCERY":
                        amount *= 1.40
                    elif cat_name == "RESTAURANTS_CAFES":
                        amount *= 1.60
                elif event == "BACK_TO_SCHOOL":
                    amount *= 1.30
                elif event == "EID_FITR":
                    amount *= 2.20

                amount = round(min(amount, max_debit_allowed), 2)
                disposable_wallet = max(0.0, disposable_wallet - amount)

                transactions.append(Transaction(
                    transaction_id=generate_transaction_id(),
                    customer_id=customer.customer_id,
                    account_id=account.account_id,
                    agency_id=account.agency_id,
                    currency=account.currency,
                    booking_date=tx_date,
                    value_date=tx_date,
                    date_id=int(tx_date.strftime("%Y%m%d")),
                    amount=amount,
                    direction="D",
                    merchant_category=cat_name,
                    merchant_label=merchant["name"],
                    merchant_acronym=merchant["name"],
                    merchant_city=merchant["city"],
                    merchant_country=merchant["country"],
                    merchant_mcc=meta["mcc"],
                    operation="CARD_PAYMENT",
                    status="BOOKED",
                ))

        if current.month == 12:
            current = current.replace(year=current.year + 1, month=1, day=1)
        else:
            current = current.replace(month=current.month + 1, day=1)

    return transactions