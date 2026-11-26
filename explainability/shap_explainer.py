from pathlib import Path

import joblib
import pandas as pd
import shap
import matplotlib.pyplot as plt


MODEL_PATH = Path(
    "models/churn/artifacts/churn/model.pkl"
)

FEATURE_PATH = Path(
    "outputs/features/test/features.parquet"
)

OUTPUT_DIR = Path(
    "explainability/artifacts"
)


def load_model():
    return joblib.load(MODEL_PATH)


def load_features(model):
    df = pd.read_parquet(
        FEATURE_PATH
    )

    feature_names = list(
        model.feature_names_in_
    )

    X = df[
        feature_names
    ].copy()

    return df, X


def compute_shap_values(
    model,
    X,
):
    explainer = shap.TreeExplainer(
        model
    )

    shap_values = explainer.shap_values(
        X
    )

    if isinstance(
        shap_values,
        list,
    ):
        values = shap_values[1]

    elif shap_values.ndim == 3:
        values = shap_values[:, :, 1]

    else:
        values = shap_values

    return (
        explainer,
        values,
    )


def save_global_explanations(
    X,
    shap_values,
):
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    mean_abs_shap = pd.DataFrame(
        {
            "feature": X.columns,
            "mean_abs_shap": abs(
                shap_values
            ).mean(axis=0),
        }
    ).sort_values(
        "mean_abs_shap",
        ascending=False,
    )

    importance_path = (
        OUTPUT_DIR
        / "global_feature_importance.csv"
    )

    mean_abs_shap.to_csv(
        importance_path,
        index=False,
    )

    directional_shap = pd.DataFrame(
        {
            "feature": X.columns,
            "mean_abs_shap": abs(
                shap_values
            ).mean(axis=0),
            "mean_shap": (
                shap_values.mean(axis=0)
            ),
            "positive_shap_pct": (
                (shap_values > 0)
                .mean(axis=0)
            ),
            "negative_shap_pct": (
                (shap_values < 0)
                .mean(axis=0)
            ),
        }
    ).sort_values(
        "mean_abs_shap",
        ascending=False,
    )

    directional_path = (
        OUTPUT_DIR
        / "shap_directional_analysis.csv"
    )

    directional_shap.to_csv(
        directional_path,
        index=False,
    )

    plt.figure(
        figsize=(10, 8)
    )

    shap.summary_plot(
        shap_values,
        X,
        show=False,
        plot_size=None,
    )

    plt.tight_layout()

    summary_path = (
        OUTPUT_DIR
        / "shap_summary.png"
    )

    plt.savefig(
        summary_path,
        dpi=200,
        bbox_inches="tight",
    )

    plt.close()

    plt.figure(
        figsize=(10, 8)
    )

    shap.summary_plot(
        shap_values,
        X,
        plot_type="bar",
        show=False,
        plot_size=None,
    )

    plt.tight_layout()

    bar_path = (
        OUTPUT_DIR
        / "shap_summary_bar.png"
    )

    plt.savefig(
        bar_path,
        dpi=200,
        bbox_inches="tight",
    )

    plt.close()

    return (
        importance_path,
        directional_path,
        summary_path,
        bar_path,
    )


def run(
    model,
    X,
    shap_values,
):
    print(
        "Saving global SHAP explanations..."
    )

    paths = save_global_explanations(
        X,
        shap_values,
    )

    for path in paths:
        print(
            "Saved:",
            path,
        )

    return paths


def main():
    print(
        "===== SHAP EXPLAINABILITY ====="
    )

    print(
        "Loading final model..."
    )

    model = load_model()

    print(
        "Model:",
        type(model).__name__,
    )

    print(
        "Loading test features..."
    )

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

    print(
        "Computing TreeSHAP..."
    )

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

    run(
        model,
        X,
        shap_values,
    )

    print(
        "\n===== COMPLETE ====="
    )


if __name__ == "__main__":
    main()
