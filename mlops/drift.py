import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from mlops.config import (
    CURRENT_FEATURES_PATH,
    DRIFT_DIR,
    DRIFT_THRESHOLD,
    REFERENCE_FEATURES_PATH,
)
from mlops.registry import get_production_model


def load_model_features(model_path):
    if not model_path.exists():
        raise FileNotFoundError(
            f"Missing production model: {model_path}"
        )

    model = joblib.load(model_path)

    if not hasattr(
        model,
        "feature_names_in_",
    ):
        raise AttributeError(
            "Production model does not expose "
            "feature_names_in_."
        )

    return list(
        model.feature_names_in_
    )


def load_model(model_path):
    if not model_path.exists():
        raise FileNotFoundError(
            f"Missing production model: {model_path}"
        )

    return joblib.load(model_path)


def load_threshold(metadata_path):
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


def load_feature_data(path):
    if not path.exists():
        raise FileNotFoundError(
            f"Missing feature dataset: {path}"
        )

    return pd.read_parquet(path)


def validate_features(
    reference,
    current,
    model_features,
):
    missing_reference = [
        feature
        for feature in model_features
        if feature not in reference.columns
    ]

    missing_current = [
        feature
        for feature in model_features
        if feature not in current.columns
    ]

    if missing_reference:
        raise ValueError(
            "Reference dataset is missing model "
            f"features: {missing_reference}"
        )

    if missing_current:
        raise ValueError(
            "Current dataset is missing model "
            f"features: {missing_current}"
        )


def calculate_psi(
    reference,
    current,
    bins=10,
):
    reference = np.asarray(
        reference,
        dtype=float,
    )

    current = np.asarray(
        current,
        dtype=float,
    )

    reference = reference[
        np.isfinite(reference)
    ]

    current = current[
        np.isfinite(current)
    ]

    if len(reference) == 0:
        return 0.0

    if len(current) == 0:
        return 0.0

    edges = np.unique(
        np.quantile(
            reference,
            np.linspace(
                0,
                1,
                bins + 1,
            ),
        )
    )

    if len(edges) < 2:
        return 0.0

    histogram_edges = edges.copy()

    histogram_edges[0] = -np.inf
    histogram_edges[-1] = np.inf

    reference_counts, _ = np.histogram(
        reference,
        bins=histogram_edges,
    )

    current_counts, _ = np.histogram(
        current,
        bins=histogram_edges,
    )

    reference_distribution = (
        reference_counts
        / reference_counts.sum()
    )

    current_distribution = (
        current_counts
        / current_counts.sum()
    )

    epsilon = 1e-6

    reference_distribution = np.clip(
        reference_distribution,
        epsilon,
        None,
    )

    current_distribution = np.clip(
        current_distribution,
        epsilon,
        None,
    )

    psi = np.sum(
        (
            current_distribution
            - reference_distribution
        )
        * np.log(
            current_distribution
            / reference_distribution
        )
    )

    return float(psi)


def calculate_prediction_drift(
    model,
    reference,
    current,
    model_features,
    threshold,
):
    reference_probabilities = (
        model.predict_proba(
            reference[model_features]
        )[:, 1]
    )

    current_probabilities = (
        model.predict_proba(
            current[model_features]
        )[:, 1]
    )

    psi = calculate_psi(
        reference_probabilities,
        current_probabilities,
    )

    return {
        "psi": psi,
        "drift_detected": (
            psi >= DRIFT_THRESHOLD
        ),
        "reference_mean_probability": float(
            reference_probabilities.mean()
        ),
        "current_mean_probability": float(
            current_probabilities.mean()
        ),
        "reference_churn_rate": float(
            (
                reference_probabilities
                >= threshold
            ).mean()
        ),
        "current_churn_rate": float(
            (
                current_probabilities
                >= threshold
            ).mean()
        ),
        "threshold": threshold,
    }


def run():
    print(
        "===== MLOPS DRIFT MONITORING ====="
    )

    production_entry = (
        get_production_model()
    )

    if production_entry is None:
        raise ValueError(
            "No production model is registered."
        )

    model_path = Path(
        production_entry["model_path"]
    )

    metadata_path = Path(
        production_entry["metadata_path"]
    )

    print(
        "\nProduction model:",
        production_entry["version"],
    )

    print(
        "Model path:",
        model_path,
    )

    print(
        "Metadata path:",
        metadata_path,
    )

    print(
        "\nLoading production model..."
    )

    model = load_model(
        model_path
    )

    model_features = (
        load_model_features(
            model_path
        )
    )

    threshold = load_threshold(
        metadata_path
    )

    print(
        "Model features:",
        len(model_features),
    )

    print(
        "Prediction threshold:",
        threshold,
    )

    print(
        "\nLoading reference features..."
    )

    reference = load_feature_data(
        REFERENCE_FEATURES_PATH
    )

    print(
        "Reference rows:",
        len(reference),
    )

    print(
        "\nLoading current features..."
    )

    current = load_feature_data(
        CURRENT_FEATURES_PATH
    )

    print(
        "Current rows:",
        len(current),
    )

    validate_features(
        reference,
        current,
        model_features,
    )

    results = []

    for feature in model_features:
        psi = calculate_psi(
            reference[feature],
            current[feature],
        )

        results.append(
            {
                "feature": feature,
                "psi": psi,
                "drift_detected": (
                    psi >= DRIFT_THRESHOLD
                ),
            }
        )

    drift_report = pd.DataFrame(
        results
    )

    drift_report = (
        drift_report.sort_values(
            "psi",
            ascending=False,
        )
        .reset_index(drop=True)
    )

    drifted_features = drift_report[
        drift_report["drift_detected"]
    ]

    feature_drift_detected = (
        len(drifted_features) > 0
    )

    prediction_drift = (
        calculate_prediction_drift(
            model,
            reference,
            current,
            model_features,
            threshold,
        )
    )

    DRIFT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    csv_path = (
        DRIFT_DIR
        / "feature_drift.csv"
    )

    drift_report.to_csv(
        csv_path,
        index=False,
    )

    summary = {
        "production_version": (
            production_entry["version"]
        ),
        "production_model": (
            production_entry["model"]
        ),
        "reference_rows": len(reference),
        "current_rows": len(current),
        "features_checked": len(
            model_features
        ),
        "drift_threshold": (
            DRIFT_THRESHOLD
        ),
        "feature_drift": {
            "drifted_features": len(
                drifted_features
            ),
            "drift_detected": (
                feature_drift_detected
            ),
            "max_psi": float(
                drift_report["psi"].max()
            ),
            "mean_psi": float(
                drift_report["psi"].mean()
            ),
            "top_drifted_features": (
                drift_report.head(10)
                .to_dict("records")
            ),
        },
        "prediction_drift": prediction_drift,
        "drift_detected": (
            feature_drift_detected
            or prediction_drift[
                "drift_detected"
            ]
        ),
    }

    json_path = (
        DRIFT_DIR
        / "drift_summary.json"
    )

    with open(
        json_path,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            summary,
            file,
            indent=4,
        )

    print(
        "\n===== DRIFT SUMMARY ====="
    )

    print(
        "Production version:",
        production_entry["version"],
    )

    print(
        "Production model:",
        production_entry["model"],
    )

    print(
        "Features checked:",
        len(model_features),
    )

    print(
        "Drift threshold:",
        DRIFT_THRESHOLD,
    )

    print(
        "Prediction threshold:",
        threshold,
    )

    print(
        "Feature drifted features:",
        len(drifted_features),
    )

    print(
        "Feature maximum PSI:",
        round(
            summary["feature_drift"]["max_psi"],
            6,
        ),
    )

    print(
        "Feature mean PSI:",
        round(
            summary["feature_drift"]["mean_psi"],
            6,
        ),
    )

    print(
        "Prediction PSI:",
        round(
            prediction_drift["psi"],
            6,
        ),
    )

    print(
        "Prediction drift detected:",
        prediction_drift[
            "drift_detected"
        ],
    )

    print(
        "Overall drift detected:",
        summary["drift_detected"],
    )

    print(
        "\nSaved:",
        csv_path,
    )

    print(
        "Saved:",
        json_path,
    )

    return summary


def main():
    return run()


if __name__ == "__main__":
    main()
