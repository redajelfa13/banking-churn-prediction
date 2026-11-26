from pathlib import Path


TARGET = "is_churn_scenario_2"

TRAIN_PATH = Path(
    "outputs/features/train/features.parquet"
)

VALIDATION_PATH = Path(
    "outputs/features/validation/features.parquet"
)

TEST_PATH = Path(
    "outputs/features/test/features.parquet"
)

ARTIFACTS_DIR = Path(
    "models/churn/scenario_2/artifacts"
)

MODEL_PATH = (
    ARTIFACTS_DIR
    / "best_model.pkl"
)

RESULTS_PATH = (
    ARTIFACTS_DIR
    / "benchmark.csv"
)

RANDOM_STATE = 42