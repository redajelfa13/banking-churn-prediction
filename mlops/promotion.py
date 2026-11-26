from datetime import datetime, timezone
import json

from mlops.config import PROJECT_ROOT
from mlops.evaluation import evaluate
from mlops.registry import (
    register_candidate_model,
    promote_candidate_model,
    get_production_model,
)

CANDIDATE_DIR = (
    PROJECT_ROOT
    / "models"
    / "churn"
    / "artifacts"
    / "candidate"
)

PROMOTION_RUNS_DIR = (
    PROJECT_ROOT
    / "mlops"
    / "artifacts"
    / "runs"
)


def _save_promotion_result(
    candidate,
    evaluation,
    decision,
    production_version,
):
    PROMOTION_RUNS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    timestamp = datetime.now(
        timezone.utc
    )

    timestamp_text = (
        timestamp.strftime(
            "%Y%m%dT%H%M%SZ"
        )
    )

    result = {
        "timestamp": timestamp.isoformat(),
        "decision": decision,
        "reason": evaluation.get(
            "reason"
        ),
        "metric": evaluation.get(
            "metric"
        ),
        "production_version": (
            production_version
        ),
        "candidate_version": (
            candidate.get("version")
        ),
        "candidate_model": (
            candidate.get("model")
        ),
        "production_value": (
            evaluation.get(
                "production_value"
            )
        ),
        "candidate_value": (
            evaluation.get(
                "candidate_value"
            )
        ),
    }

    output_path = (
        PROMOTION_RUNS_DIR
        / f"promotion_{timestamp_text}.json"
    )

    with output_path.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            result,
            file,
            indent=4,
        )

    return output_path


def promote_candidate():

    candidate_model = (
        CANDIDATE_DIR
        / "model.pkl"
    )

    candidate_metadata = (
        CANDIDATE_DIR
        / "metadata.json"
    )

    if not candidate_model.exists():
        raise FileNotFoundError(
            f"Missing candidate model: {candidate_model}"
        )

    if not candidate_metadata.exists():
        raise FileNotFoundError(
            f"Missing candidate metadata: {candidate_metadata}"
        )

    print(
        "\n===== CANDIDATE REGISTRATION ====="
    )

    candidate = register_candidate_model()

    print(
        "Candidate registered."
    )

    print(
        "Version:",
        candidate["version"],
    )

    print(
        "Model:",
        candidate["model"],
    )

    print(
        "SHA256:",
        candidate["sha256"],
    )

    production = get_production_model()

    production_version = (
        production.get("version")
        if production is not None
        else None
    )

    evaluation = evaluate()

    if evaluation["decision"] != "PROMOTE":
        print(
            "\n===== MODEL PROMOTION ====="
        )

        print(
            "Candidate rejected."
        )

        print(
            "Production model was not modified."
        )

        promotion_artifact = (
            _save_promotion_result(
                candidate=candidate,
                evaluation=evaluation,
                decision="REJECT",
                production_version=(
                    production_version
                ),
            )
        )

        print(
            "Promotion artifact:",
            promotion_artifact,
        )

        return {
            "decision": "REJECT",
            "reason": evaluation["reason"],
            "version": candidate["version"],
            "model": candidate["model"],
            "promotion_artifact": str(
                promotion_artifact
            ),
        }

    promoted = promote_candidate_model()

    production_version = (
        promoted["version"]
    )

    promotion_artifact = (
        _save_promotion_result(
            candidate=candidate,
            evaluation=evaluation,
            decision="PROMOTE",
            production_version=(
                production_version
            ),
        )
    )

    print(
        "\n===== MODEL PROMOTION ====="
    )

    print(
        "Candidate promoted to production."
    )

    print(
        "Reason:",
        evaluation["reason"],
    )

    print(
        "Version:",
        promoted["version"],
    )

    print(
        "Model:",
        promoted["model"],
    )

    print(
        "Model:",
        promoted["model_path"],
    )

    print(
        "Metadata:",
        promoted["metadata_path"],
    )

    print(
        "Promotion artifact:",
        promotion_artifact,
    )

    return {
        "decision": "PROMOTE",
        "reason": evaluation["reason"],
        "version": promoted["version"],
        "model": promoted["model"],
        "model_path": promoted["model_path"],
        "metadata_path": promoted["metadata_path"],
        "promotion_artifact": str(
            promotion_artifact
        ),
    }


def main():
    return promote_candidate()


if __name__ == "__main__":
    main()
