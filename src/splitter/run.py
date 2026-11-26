import os
import time
from datetime import datetime

from src.ingestion.loader import DataLoader
from src.ingestion.schema import TABLES

from src.splitter.context import SplitContext
from src.splitter.splitter import DataSplitter


OUTPUT_DIR = "outputs/split"


def export_split(split_name, context):

    split_dir = os.path.join(
        OUTPUT_DIR,
        split_name,
    )

    os.makedirs(
        split_dir,
        exist_ok=True,
    )

    datasets = {
        "clients": context.clients,
        "details_comptes": context.accounts,
        "soldes": context.balances,
        "transacions_clients": context.transactions_clients,
        "transactions_monetique": context.transactions_monetique,
        "credits": context.credits,
        "credits_avec_libelle": context.credits_avec_libelle,
        "pnb": context.pnb,
    }

    for name, df in datasets.items():

        path = os.path.join(
            split_dir,
            f"{name}.csv",
        )

        df.to_csv(
            path,
            index=False,
        )

        print(
            f"Exported {split_name}/{name}: {len(df):,} rows"
        )


def main():

    start = time.time()

    print("Loading datasets...")

    loader = DataLoader()

    datasets = loader.load_tables(TABLES)


    context = SplitContext(
        split_name="raw",
        clients=datasets["clients"],
        accounts=datasets["details_comptes"],
        balances=datasets["soldes"],
        transactions_clients=datasets["transacions_clients"],
        transactions_monetique=datasets["transactions_monetique"],
        credits=datasets["credits"],
        credits_avec_libelle=datasets["credits_avec_libelle"],
        pnb=datasets["pnb"],
    )


    splitter = DataSplitter()

    splits = splitter.split(context)


    for split_name, split_context in splits.items():

        export_split(
            split_name,
            split_context,
        )


    duration = time.time() - start

    print("\nSplitter completed.")
    print("-" * 50)
    print(f"Timestamp : {datetime.now()}")
    print(f"Duration  : {duration:.2f}s")
    print("-" * 50)


if __name__ == "__main__":
    main()
