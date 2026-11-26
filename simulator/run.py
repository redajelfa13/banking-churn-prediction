import gc
import psutil
import pandas as pd
from datetime import date
from pathlib import Path
from collections import defaultdict

# ===================== LOGGER =====================
from src.utils.logger import get_logger

logger = get_logger("simulator")


def log_memory(stage: str) -> None:
    ram = psutil.virtual_memory()
    logger.info(
        "MEMORY | %-15s | %.2f GB / %.2f GB (%.1f%%)",
        stage,
        ram.used / (1024 ** 3),
        ram.total / (1024 ** 3),
        ram.percent,
    )


# ===================== GENERATORS =====================
from simulator.generators.customer_generator import generate_customers
from simulator.utils.id_generator import initialize_id_counters
from simulator.generators.account_generator import generate_accounts
from simulator.generators.loan_generator import generate_loans
from simulator.generators.transaction_generator import generate_transactions

try:
    from simulator.generators.pnb_generator import generate_pnb
except ImportError:
    def generate_pnb(*args, **kwargs):
        raise ImportError(
            "generate_pnb could not be imported. Ensure simulator.generators.pnb_generator exists."
        )


# ===================== EXPORTERS =====================
from simulator.exporters.clients_exporter import ClientsExporter
from simulator.exporters.accounts_exporter import AccountsExporter
from simulator.exporters.transactions_exporter import TransactionsExporter
from simulator.exporters.pnb_exporter import PNBExporter
from simulator.exporters.loans_exporter import LoansExporter
from simulator.exporters.monetique_exporter import MonetiquExporter
from simulator.exporters.soldes_exporter import SoldesExporter
#========================engine===========================================
from simulator.engines.customer_state_engine import CustomerStateEngine

START_DATE = date(2025, 1, 1)
END_DATE = date(2025, 12, 31)


def main():
    try:
        # ---------------------
        # 1. CUSTOMERS
        # ---------------------
        print("Generating customers...")

        initialize_id_counters()

        customers = generate_customers(n=10000)

        log_memory("Customers")

        if not customers:
            raise Exception(
                "customers list is EMPTY — generator failed"
            )

        logger.info(
            "Customers generated: %s",
            f"{len(customers):,}",
        )

        # ---------------------
        # 2. ACCOUNTS
        # ---------------------
        print("Generating accounts...")

        accounts = generate_accounts(customers)

        log_memory("Accounts")

        # ---------------------
        # 3. LOANS
        # ---------------------
        print("Generating loans...")

        loans = generate_loans(customers)

        log_memory("Loans")

        # ---------------------
        # 4. TRANSACTIONS
        # ---------------------
        print("Generating transactions...")

        primary_account_by_customer = {}

        for account in accounts:
            if account.is_primary:
                primary_account_by_customer[account.customer_id] = account

        BATCH_SIZE = 1000
        transactions = []

        for start in range(0, len(customers), BATCH_SIZE):

            batch = customers[start:start + BATCH_SIZE]

            batch_transactions = []

            for customer in batch:

                account = primary_account_by_customer.get(
                    customer.customer_id
                )

                if account is None:
                    continue

                batch_transactions.extend(
                    generate_transactions(
                        customer=customer,
                        account=account,
                        start_date=START_DATE,
                        end_date=END_DATE,
                        avg_tx_per_month=25,
                    )
                )

            transactions.extend(batch_transactions)

            logger.info(
                "Batch %d completed | %d transactions",
                start // BATCH_SIZE + 1,
                len(batch_transactions),
            )

            del batch_transactions
            gc.collect()

        log_memory("Transactions")

        # ---------------------
        # 5. PNB
        # ---------------------
        print("Generating PNB...")

        accounts_by_customer = defaultdict(list)
        for account in accounts:
            accounts_by_customer[account.customer_id].append(account)

        loans_by_customer = defaultdict(list)
        for loan in loans:
            loans_by_customer[loan.customer_id].append(loan)

        txns_by_customer_month = defaultdict(list)

        for tx in transactions:
            key = (
                tx.customer_id,
                tx.booking_date.year,
                tx.booking_date.month,
            )
            txns_by_customer_month[key].append(tx)

        pnb_records = []

        for customer in customers:

            cum_pnb = 0.0
            prev_components = None

            customer_loans = loans_by_customer[customer.customer_id]
            customer_accounts = accounts_by_customer[customer.customer_id]

            for month in range(1, 13):

                month_end = date(2025, month, 28)

                if customer.opening_date and customer.opening_date > month_end:
                    continue

                monthly_txs = txns_by_customer_month[
                    (customer.customer_id, 2025, month)
                ]

                pnb = generate_pnb(
                    customer=customer,
                    accounts=customer_accounts,
                    loans=customer_loans,
                    transactions=monthly_txs,
                    month=month,
                    year=2025,
                    prev_cum_pnb=cum_pnb,
                    prev_components=prev_components,
                )

                cum_pnb = pnb.pnb_cum

                prev_components = {
                    "int_brut_cre": pnb.ind_pot_int_brut_cre_cum,
                    "chg_int_cre": pnb.ind_chg_int_cre_eco_cum,
                    "int_dep_eco": pnb.ind_pot_int_dep_eco_cum,
                    "chg_int_dep": pnb.ind_chg_int_brut_dep_cum,
                    "com_percues": pnb.ind_com_percues_cum,
                }

                pnb_records.append(pnb)

        log_memory("PNB")

        print(f"PNB rows: {len(pnb_records)}")

        # ---------------------
        # 5b. CUSTOMER STATE
        # ---------------------
        print("Updating customer states...")

        
        accounts_by_customer = defaultdict(list)
        for account in accounts:
            accounts_by_customer[account.customer_id].append(account)

        loans_by_customer = defaultdict(list)
        for loan in loans:
            loans_by_customer[loan.customer_id].append(loan)

        txns_by_customer = defaultdict(list)
        for txn in transactions:
            txns_by_customer[txn.customer_id].append(txn)

        last_pnb_by_customer = {}

        for pnb in pnb_records:
            last_pnb_by_customer[pnb.customer_id] = pnb

        customer_state_engine = CustomerStateEngine()
        customer_states = {} 

        for customer in customers:

            customer_accounts = accounts_by_customer[customer.customer_id]
            customer_loans = loans_by_customer[customer.customer_id]
            customer_txns = txns_by_customer[customer.customer_id]

            last_pnb = last_pnb_by_customer.get(customer.customer_id)

            if last_pnb:

                customer_state = customer_state_engine.evaluate(
                    customer,
                    customer_accounts,
                    customer_loans,
                    customer_txns,
                    last_pnb,
                )

                customer_states[customer.customer_id] = customer_state

                if customer_state["is_inactive"]:
                    customer.is_inactive = True

        inactive_customers = sum(
    1
    for state in customer_states.values()
    if state["is_inactive"]
)

        print(
            f"inactive customers: {inactive_customers}/{len(customers)} "
            f"({inactive_customers / len(customers) * 100:.1f}%)"
        )

        # ---------------------
        # 6. EXPORT
        # ---------------------
        print("Exporting to SQL format...")

        clients_df = ClientsExporter(customers).to_dataframe()
        accounts_df = AccountsExporter(accounts, transactions).to_dataframe()
        transactions_df = TransactionsExporter(transactions).to_dataframe()
        pnb_df = PNBExporter(pnb_records).to_dataframe()

        loans_exporter = LoansExporter(loans)

        credits_df = loans_exporter.export_credits()
        loans_libelle_df = loans_exporter.export_credits_libelle()

        monetique_df = MonetiquExporter(
            transactions,
            customers,
        ).to_dataframe()

        accounts_rows = accounts_df.to_dict("records")
        soldes_df = SoldesExporter(accounts_rows).to_dataframe()

        print("Export complete!")

        # ---------------------
        # 7. SAVE
        # ---------------------
        print("Saving CSV files...")

        Path("data").mkdir(
            parents=True,
            exist_ok=True,
        )

        def append_csv(df, path):
            file_exists = Path(path).exists()

            df.to_csv(
                path,
                mode="a" if file_exists else "w",
                header=not file_exists,
                index=False,
            )


        append_csv(clients_df, "data/clients.csv")

        append_csv(accounts_df, "data/details_comptes.csv")

        append_csv(transactions_df, "data/transacions_clients.csv")

        append_csv(pnb_df, "data/pnb.csv")

        append_csv(
            pd.DataFrame(credits_df),
            "data/credits.csv",
        )

        append_csv(
            pd.DataFrame(loans_libelle_df),
            "data/credits_avec_libelle.csv",
        )

        append_csv(
            monetique_df,
            "data/transactions_monetique.csv",
        )

        append_csv(
            soldes_df,
            "data/soldes.csv",
        )

        log_memory("CSV Saved")

        print("Simulator completed ✓")

        return {
            "customers": len(customers),
            "accounts": len(accounts),
            "transactions": len(transactions),
            "pnb_rows": len(pnb_records),
            "inactive_customers": inactive_customers,
        }
    

    except Exception as e:
        logger.exception("Simulator failed: %s", e)
        raise


if __name__ == "__main__":
    summary = main()
    print(summary)
