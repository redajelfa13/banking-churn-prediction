from datetime import datetime
import time
from .loader import DataLoader
from .validator import DataValidator
from .schema import TABLES
from .logger import logger
from .freshness import FreshnessValidator


def main():
    start_time = time.time()
    ingestion_time = datetime.now()


    try:
        loader = DataLoader()

        datasets = loader.load_tables(TABLES)
                # Remove simulator-only metadata (not valid ML features)
        # These fields describe the synthetic churn generation process
        # and would cause leakage if propagated downstream.
        # Snapshot freshness validation
        snapshots = FreshnessValidator.validate(datasets)

        if snapshots:
            logger.info(
                f"Snapshot validation passed: {snapshots}"
            )

        total_rows = 0

        for table_name, df in datasets.items():
            DataValidator.validate(
                table_name,
                df,
                datasets
            )

            rows = len(df)
            total_rows += rows

            print(f"✓ {table_name:<25} {rows:>10,} rows")

            logger.info(
                f"Loaded {table_name}: {rows:,} rows"
            )

        duration = time.time() - start_time

        logger.info(
            "INGESTION SUCCESS | "
            f"time={ingestion_time} | "
            f"tables={len(datasets)} | "
            f"rows={total_rows:,} | "
            f"duration={duration:.2f}s"
        )

        print("\nIngestion completed successfully.")
        print("-" * 50)
        print(f"Run timestamp : {ingestion_time}")
        print(f"Tables loaded : {len(datasets)}")
        print(f"Total rows    : {total_rows:,}")
        print(f"Duration      : {duration:.2f} seconds")
        print("-" * 50)

    except Exception as e:
        logger.exception(
            f"INGESTION FAILED | error={str(e)}"
        )
        raise


if __name__ == "__main__":
    main()
