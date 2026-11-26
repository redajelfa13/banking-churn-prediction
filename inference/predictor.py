from pathlib import Path

import json
import joblib
import pandas as pd

from mlops.registry import get_production_model


FEATURE_PATH = Path(
    "outputs/features/test/features.parquet"
)

OUTPUT_DIR = Path(
    "inference/artifacts/predictions"
)


def load_production_entry():
    production = get_production_model()

    if production is None:
        raise ValueError(
            "No production model is registered."
        )

    return production


def load_model(production):
    model_path = Path(
        production["model_path"]
    )

    if not model_path.exists():
        raise FileNotFoundError(
            f"Missing production model: {model_path}"
        )

    return joblib.load(
        model_path
    )


def load_threshold(production):
    metadata_path = Path(
        production["metadata_path"]
    )

    if not metadata_path.exists():
        raise FileNotFoundError(
            f"Missing model metadata: {metadata_path}"
        )

    with open(
        metadata_path,
        "r",
        encoding="utf-8",
    ) as file:
        metadata = json.load(file)

    return float(
        metadata["test_metrics"]["threshold"]
    )


def load_features():
    if not FEATURE_PATH.exists():
        raise FileNotFoundError(
            f"Missing features: {FEATURE_PATH}"
        )

    df = pd.read_parquet(
        FEATURE_PATH
    )

    if "id_client" not in df.columns:
        raise KeyError(
            "Missing required column: id_client"
        )

    return df


def prepare_model_features(
    model,
    df,
):
    feature_names = list(
        model.feature_names_in_
    )

    missing_features = [
        feature
        for feature in feature_names
        if feature not in df.columns
    ]

    if missing_features:
        raise KeyError(
            "Missing model features: "
            f"{missing_features}"
        )

    X = df[
        feature_names
    ].copy()

    if X.isna().any().any():
        raise ValueError(
            "Inference input contains "
            "missing values."
        )

    return X


def predict_model(
    model,
    X,
    threshold,
):
    probabilities = model.predict_proba(
        X
    )[:, 1]

    predictions = (
        probabilities >= threshold
    ).astype(int)

    return (
        probabilities,
        predictions,
    )


def run():
    print(
        "===== GLOBAL CHURN INFERENCE ====="
    )

    print(
        "\nLoading production registry..."
    )

    production = (
        load_production_entry()
    )

    print(
        "Version:",
        production["version"],
    )

    print(
        "Status:",
        production["status"],
    )

    print(
        "Scenario:",
        production["scenario"],
    )

    print(
        "Model:",
        production["model"],
    )

    print(
        "\nLoading production model..."
    )

    model = load_model(
        production
    )

    print(
        "Model class:",
        type(model).__name__,
    )

    print(
        "\nLoading inference features..."
    )

    df = load_features()

    print(
        "Rows:",
        len(df),
    )

    print(
        "Columns:",
        len(df.columns),
    )

    threshold = load_threshold(
        production
    )

    print(
        "Threshold:",
        threshold,
    )

    print(
        "\nPreparing model features..."
    )

    X = prepare_model_features(
        model,
        df,
    )

    print(
        "Features:",
        len(X.columns),
    )

    print(
        "\nGenerating predictions..."
    )

    probabilities, labels = (
        predict_model(
            model,
            X,
            threshold,
        )
    )

    predictions = pd.DataFrame(
        {
            "id_client": df[
                "id_client"
            ].values,
            "churn_probability": probabilities,
            "churn_prediction": labels,
        }
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = (
        OUTPUT_DIR
        / "predictions.csv"
    )

    predictions.to_csv(
        output_path,
        index=False,
    )

    print(
        "\nPrediction summary:"
    )

    print(
        "Total clients:",
        len(predictions),
    )

    print(
        "Predicted churn:",
        int(labels.sum()),
    )

    print(
        "Predicted non-churn:",
        int((labels == 0).sum()),
    )

    print(
        "Mean churn probability:",
        round(
            float(probabilities.mean()),
            6,
        ),
    )

    print(
        "\n===== COMPLETE ====="
    )

    print(
        "Saved:",
        output_path,
    )

    return predictions


def main():
    return run()


if __name__ == "__main__":
    main()
