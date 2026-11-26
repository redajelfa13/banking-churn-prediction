from .split_loader import SplitDataLoader
from pathlib import Path
from .cleaner import DataCleaner
from .validators import CleaningValidator
from .missing import MissingDataAnalyzer
from .type_converter import TypeConverter
from .type_standardizer import TypeStandardizer
from .logger import logger


def main():


    logger.info("=" * 80)
    logger.info("Cleaning pipeline started.")

    print("Loading datasets...", end="", flush=True)

    loader = SplitDataLoader()
    train_data = loader.load_split("train")
    test_data = loader.load_split("test")
    validation_data = loader.load_split("validation")


    print(" ✓")

    print("Cleaning datasets...", end="", flush=True)

    cleaner = DataCleaner()
    cleaned_train = cleaner.clean_all(train_data)
    cleaned_validation = cleaner.clean_all(validation_data)
    cleaned_test = cleaner.clean_all(test_data)

    print(" ✓")

    print("Running validation...", end="", flush=True)

    validator = CleaningValidator()

    train_row_report = validator.validate_row_counts(
    train_data,
    cleaned_train,
    )

    validation_row_report = validator.validate_row_counts(
        validation_data,
        cleaned_validation,
    )

    test_row_report = validator.validate_row_counts(
        test_data,
        cleaned_test,
    )

    train_null_report, train_clients_nulls = (
        validator.validate_nulls(cleaned_train)
    )

    validation_null_report, validation_clients_nulls = (
        validator.validate_nulls(cleaned_validation)
    )

    test_null_report, test_clients_nulls = (
        validator.validate_nulls(cleaned_test)
    )

    train_null_report, train_clients_nulls = (
    validator.validate_nulls(cleaned_train)
)

    validation_null_report, validation_clients_nulls = (
        validator.validate_nulls(cleaned_validation)
    )

    test_null_report, test_clients_nulls = (
        validator.validate_nulls(cleaned_test)
    )

    print(" ✓")

    logger.info("========== TRAIN ==========")

    logger.info("Row Count Validation")
    for line in train_row_report:
        logger.info(line)

    logger.info("")

    logger.info("Null Validation")
    for line in train_null_report:
        logger.info(line)

    logger.info("")

    logger.info("Clients Null Columns")
    if train_clients_nulls.empty:
        logger.info("None")
    else:
        logger.info(
            "\n%s",
            train_clients_nulls.to_string(),
        )


    logger.info("========== VALIDATION ==========")

    logger.info("Row Count Validation")
    for line in validation_row_report:
        logger.info(line)

    logger.info("")

    logger.info("Null Validation")
    for line in validation_null_report:
        logger.info(line)

    logger.info("")

    logger.info("Clients Null Columns")
    if validation_clients_nulls.empty:
        logger.info("None")
    else:
        logger.info(
            "\n%s",
            validation_clients_nulls.to_string(),
        )


    logger.info("========== TEST ==========")

    logger.info("Row Count Validation")
    for line in test_row_report:
        logger.info(line)

    logger.info("")

    logger.info("Null Validation")
    for line in test_null_report:
        logger.info(line)

    logger.info("")

    logger.info("Clients Null Columns")
    if test_clients_nulls.empty:
        logger.info("None")
    else:
        logger.info(
            "\n%s",
            test_clients_nulls.to_string(),
        )

    print("Analyzing missing values...", end="", flush=True)

    train_missing_report = MissingDataAnalyzer.analyze(
    cleaned_train,
    )

    validation_missing_report = MissingDataAnalyzer.analyze(
        cleaned_validation,
    )

    test_missing_report = MissingDataAnalyzer.analyze(
        cleaned_test,
    )

    print(" ✓")

    logger.info(
    "\nTRAIN Missing Data Report\n%s",
    train_missing_report.to_string(
        index=False,
    ),
    )

    logger.info(
        "\nVALIDATION Missing Data Report\n%s",
        validation_missing_report.to_string(
            index=False,
        ),
    )

    logger.info(
        "\nTEST Missing Data Report\n%s",
        test_missing_report.to_string(
            index=False,
        ),
    )

    print("Standardizing types...", end="", flush=True)

    standardized_train = TypeConverter.apply(
    cleaned_train,
    )

    standardized_validation = TypeConverter.apply(
        cleaned_validation,
    )

    standardized_test = TypeConverter.apply(
        cleaned_test,
    )

    train_type_report = TypeStandardizer.audit(
    standardized_train,
)

    validation_type_report = TypeStandardizer.audit(
        standardized_validation,
    )

    test_type_report = TypeStandardizer.audit(
        standardized_test,
    )

    print(" ✓")

    logger.info(
    "\nTRAIN Type Standardisation Audit\n%s",
    train_type_report.to_string(
        index=False,
    ),
    )

    logger.info(
        "\nVALIDATION Type Standardisation Audit\n%s",
        validation_type_report.to_string(
            index=False,
        ),
    )

    logger.info(
        "\nTEST Type Standardisation Audit\n%s",
        test_type_report.to_string(
            index=False,
        ),
    )

    logger.info("\nTRAIN Dataset Shapes")

    for name, df in standardized_train.items():
        logger.info(
            "%-25s %s",
            name,
            df.shape,
        )


    logger.info("\nVALIDATION Dataset Shapes")

    for name, df in standardized_validation.items():
        logger.info(
            "%-25s %s",
            name,
            df.shape,
        )


    logger.info("\nTEST Dataset Shapes")

    for name, df in standardized_test.items():
        logger.info(
            "%-25s %s",
            name,
            df.shape,
        )
    output_dir = Path("outputs/cleaned")

    for split_name, datasets in {
        "train": standardized_train,
        "validation": standardized_validation,
        "test": standardized_test,
    }.items():

        split_dir = output_dir / split_name
        split_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        for name, df in datasets.items():
            df.to_csv(
                split_dir / f"{name}.csv",
                index=False,
            )

    logger.info(
        "\nSaved cleaned datasets to %s",
        output_dir.resolve(),
    )
    print("Cleaning pipeline completed ✓")

    logger.info(
        "Cleaning pipeline completed successfully."
    )

    logger.info("=" * 80)

    return {
    "train": standardized_train,
    "validation": standardized_validation,
    "test": standardized_test,
}


if __name__ == "__main__":
    main()
