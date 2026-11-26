from pathlib import Path


RANDOM_STATE = 42

FEATURES_DIR = Path("outputs/features")

TRAIN_SPLIT = "train"
VALIDATION_SPLIT = "validation"
TEST_SPLIT = "test"

SCENARIOS = [
    "scenario_1",
    "scenario_2",
    "scenario_3",
]

MODELS = [
    "logistic_regression",
    "random_forest",
    "xgboost",
    "lightgbm",
    "extra_trees",
]

ARTIFACTS_DIR = Path("models/churn")
BENCHMARK_DIR = ARTIFACTS_DIR / "benchmark_results"
