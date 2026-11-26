from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent


# Production model
MODEL_PATH = (
    PROJECT_ROOT
    / "models"
    / "churn"
    / "artifacts"
    / "churn"
    / "model.pkl"
)

MODEL_METADATA_PATH = (
    PROJECT_ROOT
    / "models"
    / "churn"
    / "artifacts"
    / "churn"
    / "metadata.json"
)


# Inference
PREDICTIONS_PATH = (
    PROJECT_ROOT
    / "inference"
    / "artifacts"
    / "predictions"
    / "predictions.csv"
)


# Feature datasets
REFERENCE_FEATURES_PATH = (
    PROJECT_ROOT
    / "outputs"
    / "features"
    / "train"
    / "features.parquet"
)

CURRENT_FEATURES_PATH = (
    PROJECT_ROOT
    / "outputs"
    / "features"
    / "test"
    / "features.parquet"
)


# MLOps artifacts
MLOPS_ARTIFACTS_DIR = (
    PROJECT_ROOT
    / "mlops"
    / "artifacts"
)

RUNS_DIR = (
    MLOPS_ARTIFACTS_DIR
    / "runs"
)

DRIFT_DIR = (
    MLOPS_ARTIFACTS_DIR
    / "drift"
)


# Monitoring / drift configuration
DRIFT_THRESHOLD = 0.20
