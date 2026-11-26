from .engine import BusinessRulesEngine
from .logger import logger


def main():

    logger.info("=" * 80)
    logger.info("Business Rules pipeline started.")

    print(
        "Running business rules...",
        end="",
        flush=True,
    )

    engine = BusinessRulesEngine()

    results = engine.run()

    print(" ✓")

    logger.info("Business Rules Results")

    for split, split_results in results.items():

        logger.info(
            "[%s]",
            split.upper(),
        )

        for result in split_results:
            logger.info(result)

    logger.info(
        "Business Rules completed successfully."
    )

    logger.info("=" * 80)

    logger.info(
        "Business Rules completed ✓"
    )

    return results


if __name__ == "__main__":
    main()