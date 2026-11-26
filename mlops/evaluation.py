import json
from pathlib import Path

from mlops.config import PROJECT_ROOT
from mlops.registry import get_production_model


CANDIDATE_METADATA_PATH = (
    PROJECT_ROOT
    / "models"
    / "churn"
    / "artifacts"
    / "candidate"
    / "metadata.json"
)


def load_metadata(path):
    if not path.exists():
        raise FileNotFoundError(
            f"Missing model metadata: {path}"
        )

    with open(
        path,
        "r",
        encoding="utf-8",
    ) as file:
        return json.load(file)


def compare_models(
    production,
    candidate,
):
    production_metrics = production[
        "test_metrics"
    ]

    candidate_metrics = candidate[
        "test_metrics"
    ]

    metrics = [
        "pr_auc",
        "f1",
        "mcc",
    ]

    for metric in metrics:
        if metric not in production_metrics:
            raise KeyError(
                f"Production metadata missing metric: {metric}"
            )

        if metric not in candidate_metrics:
            raise KeyError(
                f"Candidate metadata missing metric: {metric}"
            )

    for metric in metrics:
        candidate_value = candidate_metrics[metric]
        production_value = production_metrics[metric]

        if candidate_value > production_value:
            return {
                "decision": "PROMOTE",
                "reason": (
                    f"Candidate improves {metric}: "
                    f"{candidate_value:.6f} > "
                    f"{production_value:.6f}"
                ),
                "metric": metric,
                "production_value": production_value,
                "candidate_value": candidate_value,
            }

        if candidate_value < production_value:
            return {
                "decision": "REJECT",
                "reason": (
                    f"Candidate does not improve {metric}: "
                    f"{candidate_value:.6f} < "
                    f"{production_value:.6f}"
                ),
                "metric": metric,
                "production_value": production_value,
                "candidate_value": candidate_value,
            }

    return {
        "decision": "REJECT",
        "reason": (
            "Candidate metrics are identical "
            "to production."
        ),
        "metric": None,
        "production_value": None,
        "candidate_value": None,
    }


def evaluate():
    print(
        "===== MODEL PROMOTION EVALUATION ====="
    )

    print(
        "\nLoading production metadata..."
    )

    production_entry = get_production_model()

    if production_entry is None:
        raise ValueError(
            "No production model is registered."
        )

    production = load_metadata(
        Path(production_entry["metadata_path"])
    )

    print(
        "Production:",
        production_entry["version"],
        production["scenario"],
        production["model"],
    )

    print(
        "\nLoading candidate metadata..."
    )

    candidate = load_metadata(
        CANDIDATE_METADATA_PATH
    )

    print(
        "Candidate:",
        candidate["scenario"],
        candidate["model"],
    )

    result = compare_models(
        production,
        candidate,
    )

    print(
        "\n===== EVALUATION RESULT ====="
    )

    print(
        "Decision:",
        result["decision"],
    )

    print(
        "Reason:",
        result["reason"],
    )

    return result


def main():
    evaluate()


if __name__ == "__main__":
    main()
