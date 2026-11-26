import random
from datetime import date, timedelta

from simulator.config.constants import SIMULATION_REFERENCE_DATE
from simulator.core.loan import Loan
from simulator.utils.config_loader import load_config
from simulator.utils.id_generator import generate_loan_id

loans_cfg = load_config("loans.yaml")

# Minimum age at loan disbursement (Moroccan banking practice)
MIN_AGE_AT_LOAN = 21


def _pick_loan_type(persona):
    mix = loans_cfg["global_rules"]["loan_type_mix_by_persona"].get(persona)
    if not mix:
        return None
    loan_types = list(mix.keys())
    weights = list(mix.values())
    return random.choices(loan_types, weights=weights, k=1)[0]


def _monthly_payment(amount, annual_rate, n_months):
    r = annual_rate / 12
    if r == 0:
        return round(amount / n_months, 2)
    return round(amount * r / (1 - (1 + r) ** (-n_months)), 2)


def _max_affordable_amount(
    monthly_income,
    annual_rate,
    n_months,
    max_debt_ratio,
):
    max_payment = monthly_income * max_debt_ratio
    r = annual_rate / 12

    if r == 0:
        return max_payment * n_months

    return (
        max_payment
        * (1 - (1 + r) ** (-n_months))
        / r
    )


def generate_loans(customers):
    loans = []
    probabilities = loans_cfg["global_rules"]["loan_attribution_probability"]
    loan_types_cfg = loans_cfg["loan_types"]

    for customer in customers:

        probability = probabilities.get(customer.persona, 0)

        if random.random() > probability:
            continue

        loan_type = _pick_loan_type(customer.persona)

        if loan_type is None:
            continue

        cfg = loan_types_cfg[loan_type]

        duration = random.choice(cfg["durations_months"])

        rate = (
            cfg.get("interest_rate_by_persona", {})
            .get(
                customer.persona,
                cfg.get("interest_rate_default", 0.07),
            )
        )

        max_debt_ratio = cfg.get(
            "max_debt_ratio",
            loans_cfg["global_rules"].get(
                "max_debt_ratio",
                0.45,
            ),
        )

        earliest_allowed = date(
            customer.birth_date.year + MIN_AGE_AT_LOAN,
            customer.birth_date.month,
            customer.birth_date.day,
        )

        latest_allowed = SIMULATION_REFERENCE_DATE - timedelta(days=30)

        if earliest_allowed >= latest_allowed:
            continue

        earliest_for_duration = (
            SIMULATION_REFERENCE_DATE
            - timedelta(days=duration * 30)
        )

        earliest = max(
            earliest_allowed,
            earliest_for_duration,
            customer.opening_date,
        )

        if earliest >= latest_allowed:
            continue

        days_range = (latest_allowed - earliest).days

        disbursement = earliest + timedelta(
            days=random.randint(0, days_range)
        )

        cfg_min = cfg["amount_range_mad"]["min"]
        cfg_max = cfg["amount_range_mad"]["max"]

        max_affordable = _max_affordable_amount(
            customer.monthly_income,
            rate,
            duration,
            max_debt_ratio,
        )

        effective_max = min(
            cfg_max,
            max_affordable,
        )

        if effective_max < cfg_min:
            continue

        amount = round(
            random.uniform(
                cfg_min,
                effective_max,
            ),
            2,
        )

        monthly_payment = _monthly_payment(
            amount,
            rate,
            duration,
        )

        if (
            monthly_payment / customer.monthly_income
            > max_debt_ratio
        ):
            continue

        first_installment = disbursement + timedelta(days=30)

        last_installment = disbursement + timedelta(
            days=duration * 30
        )

        elapsed_months = max(
            0,
            (
                SIMULATION_REFERENCE_DATE
                - disbursement
            ).days // 30,
        )

        paid = min(
            elapsed_months,
            duration,
        )

        remaining = duration - paid

        unpaid = 0
        in_default = False

        if remaining > 0 and random.random() < 0.05:
            unpaid = random.randint(
                1,
                min(3, remaining),
            )
            in_default = True

        cumulative_unpaid = round(
            unpaid * monthly_payment,
            2,
        )

        loans.append(
            Loan(
                loan_id=generate_loan_id(),
                customer_id=customer.customer_id,
                loan_type=loan_type,
                amount_disbursed_mad=amount,
                monthly_payment_mad=monthly_payment,
                interest_rate_annual=rate,
                duration_months=duration,
                n_installments_total=duration,
                n_installments_remaining=remaining,
                n_installments_unpaid=unpaid,
                is_active=(remaining > 0),
                is_in_default=in_default,
                cumulative_unpaid_mad=cumulative_unpaid,
                disbursement_date=disbursement,
                first_installment_date=first_installment,
                last_installment_date=last_installment,
                agency_id=customer.agency_id,
            )
        )

    return loans
