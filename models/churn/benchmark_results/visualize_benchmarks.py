from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


BASE_DIR = Path("models/churn")

OUTPUT_DIR = BASE_DIR / "benchmark_results"

SCENARIOS = {
    "scenario_1": BASE_DIR / "scenario_1/artifacts/benchmark.csv",
    "scenario_2": BASE_DIR / "scenario_2/artifacts/benchmark.csv",
    "scenario_3": BASE_DIR / "scenario_3/artifacts/benchmark.csv",
}


METRICS = [
    "f1",
    "roc_auc",
    "pr_auc",
    "precision",
    "recall",
]


def create_chart(scenario, df):

    plt.figure(figsize=(10, 6))

    x = df["model"]

    for metric in METRICS:
        plt.plot(
            x,
            df[metric],
            marker="o",
            label=metric,
        )

    plt.title(
        f"{scenario} model benchmark"
    )

    plt.ylabel("Score")
    plt.xlabel("Model")

    plt.xticks(
        rotation=45,
        ha="right",
    )

    plt.ylim(
        0,
        1,
    )

    plt.legend()
    plt.grid(True)

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / f"{scenario}_benchmark.png",
        dpi=300,
    )

    plt.close()


def main():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    summary = []

    for scenario, path in SCENARIOS.items():

        df = pd.read_csv(path)

        create_chart(
            scenario,
            df,
        )

        best = (
            df.sort_values(
                "f1",
                ascending=False,
            )
            .iloc[0]
        )

        summary.append(
            {
                "scenario": scenario,
                "best_model": best["model"],
                "f1": best["f1"],
                "roc_auc": best["roc_auc"],
                "pr_auc": best["pr_auc"],
                "precision": best["precision"],
                "recall": best["recall"],
            }
        )


    pd.DataFrame(summary).to_csv(
        OUTPUT_DIR / "scenarios_summary.csv",
        index=False,
    )


if __name__ == "__main__":
    main()
