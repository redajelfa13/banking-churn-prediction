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

IMPORTANCE_PATH = Path(
    "explainability/artifacts/global_feature_importance.csv"
)

OUTPUT_DIR = Path(
    "explainability/artifacts/dependence"
)


def load_model():
    return joblib.load(
        MODEL_PATH
    )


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

    return X


def compute_shap_values(
    model,
    X,
):
    explainer = shap.TreeExplainer(
        model
    )

    raw_values = explainer.shap_values(
        X
    )

    if isinstance(
        raw_values,
        list,
    ):
        values = raw_values[1]

    elif raw_values.ndim == 3:
        values = raw_values[:, :, 1]

    else:
        values = raw_values

    return values


def load_top_features(
    top_n=5,
):
    importance = pd.read_csv(
        IMPORTANCE_PATH
    )

    return (
        importance
        .sort_values(
            "mean_abs_shap",
            ascending=False,
        )
        .head(top_n)["feature"]
        .tolist()
    )


def format_feature_name(
    feature,
):
    return (
        str(feature)
        .replace(
            "_",
            " ",
        )
        .title()
    )


def save_dependence_plots(
    X,
    shap_values,
    features,
):
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Remove stale plots from previous generations.
    for old_plot in OUTPUT_DIR.glob(
        "*.png"
    ):
        old_plot.unlink()

    saved_paths = []

    for rank, feature in enumerate(
        features,
        start=1,
    ):
        feature_index = (
            X.columns.get_loc(
                feature
            )
        )

        feature_title = format_feature_name(
            feature
        )

        figure = plt.figure(
            figsize=(10, 7)
        )

        shap.dependence_plot(
            feature_index,
            shap_values,
            X,
            interaction_index="auto",
            show=False,
        )

        plt.title(
            f"SHAP Dependence — {feature_title}",
            fontsize=13,
            pad=12,
        )

        plt.xlabel(
            feature_title
        )

        plt.ylabel(
            "SHAP value"
        )

        plt.tight_layout()

        output_path = (
            OUTPUT_DIR
            / f"{rank:02d}_{feature}.png"
        )

        figure.savefig(
            output_path,
            dpi=200,
            bbox_inches="tight",
        )

        plt.close(
            figure
        )

        saved_paths.append(
            output_path
        )

    return saved_paths


def run(
    X,
    shap_values,
):
    print(
        "Loading global feature importance..."
    )

    top_features = load_top_features(
        top_n=5
    )

    print(
        "\nTop features:"
    )

    for rank, feature in enumerate(
        top_features,
        start=1,
    ):
        print(
            f"{rank}. {feature}"
        )

    print(
        "\nCleaning old dependence plots..."
    )

    print(
        "\nGenerating dependence plots..."
    )

    paths = save_dependence_plots(
        X,
        shap_values,
        top_features,
    )

    for path in paths:
        print(
            "Saved:",
            path,
        )

    return paths


def main():
    print(
        "===== SHAP DEPENDENCE ANALYSIS ====="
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

    X = load_features(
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

    shap_values = compute_shap_values(
        model,
        X,
    )

    print(
        "SHAP matrix:",
        shap_values.shape,
    )

    run(
        X,
        shap_values,
    )

    print(
        "\n===== COMPLETE ====="
    )


if __name__ == "__main__":
    main()
