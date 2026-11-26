from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from explainability.shap_explainer import (
    load_model,
    load_features,
    compute_shap_values,
    run as run_global_shap,
)

from explainability.scenario_shap import (
    run as run_scenario_shap,
)

from explainability.dependence import (
    run as run_dependence,
)


def main():

    print("\n========================================")
    print("       EXPLAINABILITY PIPELINE")
    print("========================================")

    print("\n\n===== 1. PREPARING GLOBAL SHAP =====")

    print("Loading final model...")
    model = load_model()

    print(
        "Model:",
        type(model).__name__,
    )

    print("Loading test features...")
    df, X = load_features(
        model
    )

    print(
        "Rows:",
        len(X),
    )

    print(
        "Features:",
        len(X.columns),
    )

    if X.isna().any().any():
        raise ValueError(
            "SHAP input contains missing values."
        )

    print("Computing TreeSHAP...")
    explainer, shap_values = (
        compute_shap_values(
            model,
            X,
        )
    )

    print(
        "SHAP matrix:",
        shap_values.shape,
    )

    print("\n\n===== 2. GLOBAL SHAP =====")

    run_global_shap(
        model,
        X,
        shap_values,
    )

    print("\n\n===== 3. SHAP DEPENDENCE =====")

    run_dependence(
        X,
        shap_values,
    )

    print("\n\n===== 4. SCENARIO SHAP =====")

    run_scenario_shap()

    print("\n\n========================================")
    print("   EXPLAINABILITY PIPELINE COMPLETE")
    print("========================================")


if __name__ == "__main__":
    main()
