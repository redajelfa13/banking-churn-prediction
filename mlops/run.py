from mlops.monitoring import main as monitoring_pipeline
from mlops.drift import main as drift_pipeline
from mlops.promotion import main as promotion_pipeline


def main():
    print("\n===== MLOPS PIPELINE =====")

    print("\nRunning monitoring...")
    monitoring_pipeline()
    print("Monitoring completed ✓")

    print("\nRunning drift detection...")
    drift_result = drift_pipeline()
    print("Drift detection completed ✓")

    if drift_result["drift_detected"]:
        print(
            "\nDrift detected."
            "\nModel promotion will be skipped."
        )

        print(
            "\n===== MLOPS PIPELINE FINISHED ====="
        )

        return {
            "monitoring": "completed",
            "drift": drift_result,
            "promotion": "skipped",
        }

    print("\nNo drift detected.")

    print("\nRunning model promotion...")
    promotion_result = promotion_pipeline()
    print("Model promotion completed ✓")

    print(
        "\n===== MLOPS PIPELINE FINISHED ====="
    )

    return {
        "monitoring": "completed",
        "drift": drift_result,
        "promotion": promotion_result,
    }


if __name__ == "__main__":
    main()
