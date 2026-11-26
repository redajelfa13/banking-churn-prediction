from datetime import datetime, timezone
import json

import pandas as pd

from mlops.config import (
    MODEL_METADATA_PATH,
    PREDICTIONS_PATH,
    RUNS_DIR,
)


def load_predictions():
    if not PREDICTIONS_PATH.exists():
        raise FileNotFoundError(
            f"Missing predictions: {PREDICTIONS_PATH}"
        )

    df = pd.read_csv(
        PREDICTIONS_PATH
    )

    required_columns = {
        "id_client",
        "churn_probability",
        "churn_prediction",
    }

    missing_columns = (
        required_columns
        - set(df.columns)
    )

    if missing_columns:
        raise ValueError(
            "Missing prediction columns: "
            f"{sorted(missing_columns)}"
        )

    return df


def load_model_metadata():
    if not MODEL_METADATA_PATH.exists():
        raise FileNotFoundError(
            f"Missing model metadata: "
            f"{MODEL_METADATA_PATH}"
        )

    with open(
        MODEL_METADATA_PATH,
        "r",
        encoding="utf-8",
    ) as file:
        return json.load(file)


def run():
    print(
        "===== MLOPS MONITORING JOB ====="
    )

    print(
        "\nLoading predictions..."
    )

    predictions = load_predictions()

    print(
        "Clients:",
        len(predictions),
    )

    print(
        "Loading model metadata..."
    )

    metadata = load_model_metadata()

    probabilities = (
        predictions["churn_probability"]
    )

    labels = (
        predictions["churn_prediction"]
    )

    total_clients = len(predictions)
    predicted_churn = int(labels.sum())
    predicted_non_churn = (
        total_clients
        - predicted_churn
    )

    churn_rate = (
        predicted_churn / total_clients
        if total_clients
        else 0.0
    )

    report = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "model": {
            "scenario": metadata["scenario"],
            "model": metadata["model"],
            "threshold": metadata[
                "test_metrics"
            ]["threshold"],
        },
        "inference": {
            "total_clients": total_clients,
            "predicted_churn": predicted_churn,
            "predicted_non_churn": predicted_non_churn,
            "predicted_churn_rate": churn_rate,
            "mean_churn_probability": float(
                probabilities.mean()
            ),
            "median_churn_probability": float(
                probabilities.median()
            ),
            "min_churn_probability": float(
                probabilities.min()
            ),
            "max_churn_probability": float(
                probabilities.max()
            ),
        },
        "model_test_metrics": metadata[
            "test_metrics"
        ],
    }

    RUNS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    timestamp = datetime.now(
        timezone.utc
    ).strftime(
        "%Y%m%dT%H%M%SZ"
    )

    output_path = (
        RUNS_DIR
        / f"monitoring_{timestamp}.json"
    )

    with open(
        output_path,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            report,
            file,
            indent=4,
        )

    print(
        "\n===== MONITORING SUMMARY ====="
    )

    print(
        "Scenario:",
        metadata["scenario"],
    )

    print(
        "Model:",
        metadata["model"],
    )

    print(
        "Total clients:",
        total_clients,
    )

    print(
        "Predicted churn:",
        predicted_churn,
    )

    print(
        "Predicted churn rate:",
        round(
            churn_rate,
            6,
        ),
    )

    print(
        "Mean probability:",
        round(
            float(probabilities.mean()),
            6,
        ),
    )

    print(
        "\nSaved:",
        output_path,
    )

    return report


def main():
    return run()


if __name__ == "__main__":
    main()
