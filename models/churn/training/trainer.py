from pathlib import Path
import ast
import json
import joblib
import pandas as pd

from models.churn.common.evaluator import ClassificationEvaluator
from models.churn.common.models import (
    LogisticRegressionTrainer,
    RandomForestTrainer,
    ExtraTreesTrainer,
    XGBoostTrainer,
    LightGBMTrainer,
)

from models.churn.scenario_1.loader import Scenario1Loader
from models.churn.scenario_2.loader import Scenario2Loader
from models.churn.scenario_3.loader import Scenario3Loader


MODEL_MAP = {
    "Logistic Regression": LogisticRegressionTrainer,
    "Random Forest": RandomForestTrainer,
    "Extra Trees": ExtraTreesTrainer,
    "XGBoost": XGBoostTrainer,
    "LightGBM": LightGBMTrainer,
}


SCENARIO_LOADERS = {
    "scenario_1": Scenario1Loader,
    "scenario_2": Scenario2Loader,
    "scenario_3": Scenario3Loader,
}


class ChurnTrainingPipeline:

    def __init__(
        self,
        benchmark_dir="models/churn",
        tuning_dir="models/churn/tuning/results",
        output_dir="models/churn/artifacts/candidate",
    ):
        self.benchmark_dir = Path(benchmark_dir)
        self.tuning_dir = Path(tuning_dir)
        self.output_dir = Path(output_dir)

        self.output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    def select_scenario(self):

        results = []

        for scenario in SCENARIO_LOADERS:

            benchmark_path = (
                self.benchmark_dir
                / scenario
                / "artifacts"
                / "benchmark.csv"
            )

            if not benchmark_path.exists():
                raise FileNotFoundError(
                    f"Missing benchmark: {benchmark_path}"
                )

            df = pd.read_csv(benchmark_path)

            if df.empty:
                raise ValueError(
                    f"Empty benchmark: {benchmark_path}"
                )

            best = (
                df.sort_values(
                    [
                        "pr_auc",
                        "f1",
                        "mcc",
                    ],
                    ascending=False,
                )
                .iloc[0]
            )

            results.append(
                {
                    "scenario": scenario,
                    "model": best["model"],
                    "pr_auc": float(best["pr_auc"]),
                    "f1": float(best["f1"]),
                    "mcc": float(best["mcc"]),
                }
            )

        scenario_results = pd.DataFrame(results)

        winner = (
            scenario_results
            .sort_values(
                [
                    "pr_auc",
                    "f1",
                    "mcc",
                ],
                ascending=False,
            )
            .iloc[0]
        )

        return (
            winner["scenario"],
            scenario_results,
        )

    def load_champion(self, scenario):

        path = (
            self.tuning_dir
            / f"{scenario}_tuning.csv"
        )

        if not path.exists():
            raise FileNotFoundError(
                f"Missing tuning results: {path}"
            )

        df = pd.read_csv(path)

        if df.empty:
            raise ValueError(
                f"Empty tuning results: {path}"
            )

        if "best_pr_auc" not in df.columns:
            raise ValueError(
                f"Tuning results must contain "
                f"'best_pr_auc': {path}"
            )

        champion = (
            df.sort_values(
                [
                    "best_pr_auc",
                ],
                ascending=False,
            )
            .iloc[0]
        )

        model_name = champion["model"]

        if model_name not in MODEL_MAP:
            raise ValueError(
                f"Unknown model: {model_name}"
            )

        params = ast.literal_eval(
            champion["best_params"]
        )

        return (
            model_name,
            params,
            float(champion["best_pr_auc"]),
        )

    def train(self):

        print("\n==============================")
        print("Final churn model training")
        print("==============================")

        scenario, scenario_results = (
            self.select_scenario()
        )

        print("\nScenario benchmark results:")
        print(
            scenario_results[
                [
                    "scenario",
                    "model",
                    "pr_auc",
                    "f1",
                    "mcc",
                ]
            ].to_string(index=False)
        )

        print(
            f"\nWinning scenario: {scenario}"
        )

        model_name, params, tuning_pr_auc = (
            self.load_champion(scenario)
        )

        print(
            f"Winning model: {model_name}"
        )

        print(
            f"Optuna parameters: {params}"
        )

        loader_class = SCENARIO_LOADERS[
            scenario
        ]

        datasets = (
            loader_class()
            .load_datasets()
        )

        x_train = datasets["train"]["x"]
        y_train = datasets["train"]["y"]

        x_validation = datasets["validation"]["x"]
        y_validation = datasets["validation"]["y"]

        x_test = datasets["test"]["x"]
        y_test = datasets["test"]["y"]

        x_development = pd.concat(
            [
                x_train,
                x_validation,
            ],
            axis=0,
        )

        y_development = pd.concat(
            [
                y_train,
                y_validation,
            ],
            axis=0,
        )

        print(
            f"\nDevelopment samples: "
            f"{len(x_development):,}"
        )

        print(
            f"Test samples: "
            f"{len(x_test):,}"
        )

        trainer_class = MODEL_MAP[
            model_name
        ]

        trainer = trainer_class(
            params=params
        )

        trainer.fit(
            x_development,
            y_development,
        )

        print(
            "\nFinal model trained on "
            "TRAIN + VALIDATION."
        )

        print(
            "Evaluating on untouched TEST..."
        )

        metrics = ClassificationEvaluator.evaluate(
            trainer.get_model(),
            x_test,
            y_test,
        )

        joblib.dump(
            trainer.get_model(),
            self.output_dir / "model.pkl",
        )

        metadata = {
            "scenario": scenario,
            "model": model_name,
            "params": params,
            "tuning_best_pr_auc": tuning_pr_auc,
            "training_data": "train + validation",
            "test_data": "untouched test",
            "development_samples": len(
                x_development
            ),
            "test_samples": len(x_test),
            "scenario_benchmarks": (
                scenario_results.to_dict(
                    orient="records"
                )
            ),
            "test_metrics": metrics,
        }

        with open(
            self.output_dir / "metadata.json",
            "w",
        ) as f:
            json.dump(
                metadata,
                f,
                indent=4,
                default=lambda x: (
                    x.item()
                    if hasattr(x, "item")
                    else x
                ),
            )

        print("\nFinal test metrics:")
        print(metrics)

        print(
            f"\nModel saved to: "
            f"{self.output_dir / 'model.pkl'}"
        )

        return metrics
