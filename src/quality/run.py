from pprint import pformat

from src.ingestion.loader import DataLoader
from src.ingestion.schema import TABLES

from .checks import (
    ConstantColumnCheck,
    DuplicateRowsCheck,
    ForeignKeyCheck,
    FutureDateCheck,
    HighCardinalityCheck,
    PrimaryKeyCheck,
    PrimaryKeyNullCheck,
)
from .engine import QualityEngine
from .profiler import DataProfiler
from .duplicates import DuplicateAnalyzer
from .outliers import OutlierAnalyzer
from .consistency import ConsistencyChecker
from .referential import ReferentialIntegrityChecker
from .logger import logger
from src.utils.logger import (
    log_stage_start,
    log_stage_end,
)

import time


def _quality_status(results):
    statuses = [
        result.status.upper()
        for result in results
    ]

    if "FAIL" in statuses:
        return "FAIL"

    if "WARNING" in statuses:
        return "WARNING"

    return "PASS"


def main():

    print("Loading datasets... ", end="")

    loader = DataLoader()
    datasets = loader.load_tables(TABLES)

    print("✓")

    engine = QualityEngine()

    engine.register(PrimaryKeyNullCheck())
    engine.register(PrimaryKeyCheck())
    engine.register(ForeignKeyCheck())
    engine.register(DuplicateRowsCheck())
    engine.register(ConstantColumnCheck())
    engine.register(FutureDateCheck())
    engine.register(HighCardinalityCheck())

    start_time = time.perf_counter()

    log_stage_start(
        logger,
        "Quality",
    )

    all_results = []

    for table_name, df in datasets.items():

        logger.info("=" * 80)
        logger.info(table_name.upper())

        results = engine.run(
            table_name,
            df,
            datasets,
        )

        all_results.extend(results)

        for result in results:
            logger.info(pformat(result))

        profile = DataProfiler.profile_table(
            table_name,
            df,
        )

        logger.info(
            "\nProfiler Report\n%s",
            pformat(profile),
        )

    quality_status = _quality_status(all_results)

    logger.info(
        "\nData Quality Status: %s",
        quality_status,
    )

    logger.info(
        "\nDuplicate Analysis\n%s",
        DuplicateAnalyzer.analyze(
            datasets
        ).to_string(index=False),
    )

    logger.info(
        "\nOutlier Analysis\n%s",
        OutlierAnalyzer.analyze(
            datasets
        ).to_string(index=False),
    )

    logger.info(
        "\nClient Consistency\n%s",
        pformat(
            ConsistencyChecker.check_clients(
                datasets
            )
        ),
    )

    logger.info(
        "\nLoan Consistency\n%s",
        pformat(
            ConsistencyChecker.check_loans(
                datasets
            )
        ),
    )

    logger.info(
        "\nReferential Integrity\n%s",
        pformat(
            ReferentialIntegrityChecker.check(
                datasets
            )
        ),
    )

    logger.info(
        "Quality pipeline execution completed."
    )

    duration = time.perf_counter() - start_time

    log_stage_end(
        logger,
        "Quality",
        duration,
    )

    print(
        f"Quality pipeline completed ✓ "
        f"(data quality status: {quality_status})"
    )


if __name__ == "__main__":
    main()
