from pathlib import Path

import pandas as pd

from models.churn.scenario_1.loader import Scenario1Loader
from models.churn.scenario_2.loader import Scenario2Loader
from models.churn.scenario_3.loader import Scenario3Loader

from .tuner import OptunaTuner
from .search_spaces import MODEL_BUILDERS


OUTPUT_DIR = Path(
    "models/churn/tuning/results"
)

BASE_DIR = Path(
    "models/churn"
)


# ======================================================
# TUNING CONFIGURATION
# ======================================================

TOP_MODELS = 2
N_TRIALS = 20
CV_FOLDS = 3


SCENARIOS = {
    "scenario_1": {
        "loader": Scenario1Loader,
        "benchmark": BASE_DIR / "scenario_1/artifacts/benchmark.csv",
    },
    "scenario_2": {
        "loader": Scenario2Loader,
        "benchmark": BASE_DIR / "scenario_2/artifacts/benchmark.csv",
    },
    "scenario_3": {
        "loader": Scenario3Loader,
        "benchmark": BASE_DIR / "scenario_3/artifacts/benchmark.csv",
    },
}


def get_top_models(benchmark_path):

    df = pd.read_csv(
        benchmark_path
    )

    df = df.sort_values(
        [
            "pr_auc",
            "f1",
            "mcc",
        ],
        ascending=False,
    )

    return (
        df["model"]
        .head(TOP_MODELS)
        .tolist()
    )


def tune_scenario(
    scenario_name,
    config,
):

    print(
        f"\nTuning {scenario_name}"
    )

    selected_models = get_top_models(
        config["benchmark"]
    )

    print(
        "Selected models:",
        selected_models,
    )

    datasets = config["loader"]().load_datasets()

    X = datasets["train"]["x"]
    y = datasets["train"]["y"]

    X = X.sample(
        frac=0.5,
        random_state=42,
    )

    y = y.loc[X.index]

    print(
        f"Tuning on {len(X):,} samples"
    )

    results = []

    for model_name in selected_models:

        if model_name not in MODEL_BUILDERS:
            print(
                f"Skipping {model_name}: no tuning space"
            )
            continue

        print(
            f"  Model: {model_name}"
        )

        tuner = OptunaTuner(
            model_builder=MODEL_BUILDERS[model_name],
            n_trials=N_TRIALS,
            cv_folds=CV_FOLDS,
        )

        result = tuner.optimize(
            X,
            y,
        )

        results.append(
            {
                "scenario": scenario_name,
                "model": model_name,
                "best_pr_auc": result["best_pr_auc"],
                "best_params": result["best_params"],
            }
        )

    return pd.DataFrame(results)


def main():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    for scenario, config in SCENARIOS.items():

        result = tune_scenario(
            scenario,
            config,
        )

        result.to_csv(
            OUTPUT_DIR / f"{scenario}_tuning.csv",
            index=False,
        )


if __name__ == "__main__":
    main()
