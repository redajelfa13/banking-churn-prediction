from pathlib import Path

import pandas as pd


BASE_DIR = Path("models/churn")

OUTPUT_PATH = (
    BASE_DIR
    / "benchmark_results"
    / "global_model_selection.csv"
)


SCENARIOS = {
    "scenario_1": BASE_DIR / "scenario_1/artifacts/benchmark.csv",
    "scenario_2": BASE_DIR / "scenario_2/artifacts/benchmark.csv",
    "scenario_3": BASE_DIR / "scenario_3/artifacts/benchmark.csv",
}


def main():

    winners = []

    for scenario, path in SCENARIOS.items():

        df = pd.read_csv(path)

        best_model = (
            df.sort_values(
                "f1",
                ascending=False,
            )
            .iloc[0]
        )

        winners.append(
            {
                "scenario": scenario,
                "model": best_model["model"],
                "f1": best_model["f1"],
                "roc_auc": best_model["roc_auc"],
                "pr_auc": best_model["pr_auc"],
                "precision": best_model["precision"],
                "recall": best_model["recall"],
            }
        )

    result = pd.DataFrame(winners)

    global_best = (
        result.sort_values(
            "f1",
            ascending=False,
        )
        .iloc[0]
    )

    result["global_winner"] = False

    result.loc[
        result["scenario"] == global_best["scenario"],
        "global_winner",
    ] = True

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    result.to_csv(
        OUTPUT_PATH,
        index=False,
    )

    print("Global best scenario:")
    print(global_best)


if __name__ == "__main__":
    main()
