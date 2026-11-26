from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import shap


BASE_MODEL_DIR = Path(
    "models/churn/artifacts"
)

FEATURE_PATH = Path(
    "outputs/features/test/features.parquet"
)

OUTPUT_DIR = Path(
    "explainability/artifacts/scenario"
)

SCENARIOS = {
    "scenario_1": "is_churn_scenario_1",
    "scenario_2": "is_churn_scenario_2",
    "scenario_3": "is_churn_scenario_3",
}


def load_model(
    scenario_name,
):
    model_path = (
        BASE_MODEL_DIR
        / scenario_name
        / "model.pkl"
    )

    if not model_path.exists():
        raise FileNotFoundError(
            f"Missing model: {model_path}"
        )

    return joblib.load(
        model_path
    )


def load_data(model):
    df = pd.read_parquet(
        FEATURE_PATH
    )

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

    return df, X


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


def compute_scenario_importance(
    X,
    shap_values,
    scenario_series,
):
    scenario_mask = (
        scenario_series.to_numpy() == 1
    )

    scenario_values = shap_values[
        scenario_mask
    ]

    if len(scenario_values) == 0:
        return None

    result = pd.DataFrame(
        {
            "feature": X.columns,
            "mean_abs_shap": (
                abs(
                    scenario_values
                ).mean(axis=0)
            ),
            "mean_shap": (
                scenario_values.mean(
                    axis=0
                )
            ),
        }
    )

    result["positive_shap_pct"] = (
        scenario_values > 0
    ).mean(axis=0)

    result["negative_shap_pct"] = (
        scenario_values < 0
    ).mean(axis=0)

    result["sample_size"] = len(
        scenario_values
    )

    return result.sort_values(
        "mean_abs_shap",
        ascending=False,
    )


def save_scenario_results(
    scenario_name,
    result,
):
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    csv_path = (
        OUTPUT_DIR
        / f"{scenario_name}_shap.csv"
    )

    result.to_csv(
        csv_path,
        index=False,
    )

    return csv_path


def save_scenario_plot(
    scenario_name,
    result,
):
    top = (
        result
        .head(15)
        .sort_values(
            "mean_abs_shap",
            ascending=True,
        )
    )

    plt.figure(
        figsize=(10, 8)
    )

    plt.barh(
        top["feature"],
        top["mean_abs_shap"],
    )

    plt.xlabel(
        "Mean Absolute SHAP Value"
    )

    plt.ylabel(
        "Feature"
    )

    plt.title(
        f"SHAP Importance — {scenario_name}"
    )

    plt.tight_layout()

    path = (
        OUTPUT_DIR
        / f"{scenario_name}_shap_importance.png"
    )

    plt.savefig(
        path,
        dpi=200,
        bbox_inches="tight",
    )

    plt.close()

    return path


def save_scenario_comparison(
    scenario_results,
):
    comparison = pd.DataFrame()

    for (
        scenario_name,
        result,
    ) in scenario_results.items():

        ranked = result[
            [
                "feature",
                "mean_abs_shap",
            ]
        ].copy()

        ranked = ranked.rename(
            columns={
                "mean_abs_shap": (
                    f"{scenario_name}"
                    "_mean_abs_shap"
                )
            }
        )

        if comparison.empty:
            comparison = ranked

        else:
            comparison = comparison.merge(
                ranked,
                on="feature",
                how="outer",
            )

    comparison = comparison.fillna(
        0
    )

    scenario_columns = [
        column
        for column in comparison.columns
        if column.endswith(
            "_mean_abs_shap"
        )
    ]

    comparison[
        "overall_mean_abs_shap"
    ] = comparison[
        scenario_columns
    ].mean(axis=1)

    comparison[
        "dominant_scenario"
    ] = (
        comparison[
            scenario_columns
        ]
        .idxmax(axis=1)
        .str.replace(
            "_mean_abs_shap",
            "",
            regex=False,
        )
    )

    comparison = comparison.sort_values(
        "overall_mean_abs_shap",
        ascending=False,
    )

    csv_path = (
        OUTPUT_DIR
        / "scenario_shap_summary.csv"
    )

    comparison.to_csv(
        csv_path,
        index=False,
    )

    return csv_path


def run():
    print(
        "===== SCENARIO SHAP ANALYSIS ====="
    )

    if not FEATURE_PATH.exists():
        raise FileNotFoundError(
            f"Missing test features: "
            f"{FEATURE_PATH}"
        )

    scenario_results = {}
    saved_paths = []

    print(
        "\n===== SCENARIO ANALYSIS ====="
    )

    for (
        scenario_name,
        label_column,
    ) in SCENARIOS.items():

        print(
            f"\n===== {scenario_name.upper()} ====="
        )

        print(
            "Loading production scenario model..."
        )

        model = load_model(
            scenario_name
        )

        print(
            "Model:",
            type(model).__name__,
        )

        print(
            "Model source: scenario artifact"
        )

        print(
            "Loading test features..."
        )

        df, X = load_data(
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

        if label_column not in df.columns:
            raise KeyError(
                f"Missing scenario column: "
                f"{label_column}"
            )

        scenario_mask = df[
            label_column
        ]

        sample_size = int(
            scenario_mask.sum()
        )

        print(
            "Label:",
            label_column,
        )

        print(
            "Positive clients:",
            sample_size,
        )

        if X.isna().any().any():
            raise ValueError(
                "SHAP input contains "
                f"missing values for "
                f"{scenario_name}."
            )

        print(
            "Computing TreeSHAP..."
        )

        shap_values = (
            compute_shap_values(
                model,
                X,
            )
        )

        print(
            "SHAP matrix:",
            shap_values.shape,
        )

        expected_shape = (
            len(X),
            len(X.columns),
        )

        if shap_values.shape != expected_shape:
            raise ValueError(
                "Unexpected SHAP matrix "
                f"shape for {scenario_name}: "
                f"{shap_values.shape}"
            )

        result = (
            compute_scenario_importance(
                X,
                shap_values,
                scenario_mask,
            )
        )

        if result is None:
            print(
                "No positive clients — skipped."
            )
            continue

        scenario_results[
            scenario_name
        ] = result

        csv_path = (
            save_scenario_results(
                scenario_name,
                result,
            )
        )

        plot_path = (
            save_scenario_plot(
                scenario_name,
                result,
            )
        )

        saved_paths.extend(
            [
                csv_path,
                plot_path,
            ]
        )

        print(
            "Top 5 features:"
        )

        for (
            _,
            row,
        ) in result.head(5).iterrows():

            print(
                f"  {row['feature']}: "
                f"{row['mean_abs_shap']:.6f}"
            )

    if scenario_results:
        comparison_path = (
            save_scenario_comparison(
                scenario_results
            )
        )

        saved_paths.append(
            comparison_path
        )

    for path in saved_paths:
        print(
            "Saved:",
            path,
        )

    return saved_paths


def main():
    run()


if __name__ == "__main__":
    main()
