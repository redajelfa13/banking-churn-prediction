from pathlib import Path

import pandas as pd
import joblib

from .evaluator import ClassificationEvaluator


class Experiment:

    def __init__(
        self,
        scenario_name,
        trainer,
        models,
        output_dir,
    ):
        self.scenario_name = scenario_name
        self.trainer = trainer
        self.models = models
        self.output_dir = Path(output_dir)

    def run(
        self,
        x_train,
        y_train,
        x_validation,
        y_validation,
    ):

        results = []

        best_model = None
        best_score = None

        for model_trainer in self.models:

            trained_model = self.trainer.train(
                trainer=model_trainer,
                x_train=x_train,
                y_train=y_train,
            )

            metrics = ClassificationEvaluator.evaluate(
                trained_model,
                x_validation,
                y_validation,
            )

            metrics["model"] = model_trainer.name()

            results.append(metrics)

            current_score = (
                metrics["pr_auc"],
                metrics["f1"],
                metrics["mcc"],
            )

            if (
                best_score is None
                or current_score > best_score
            ):
                best_score = current_score
                best_model = trained_model.get_model()

        results = (
            pd.DataFrame(results)
            .sort_values(
                [
                    "pr_auc",
                    "f1",
                    "mcc",
                ],
                ascending=False,
            )
            .reset_index(drop=True)
        )

        self.output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        joblib.dump(
            best_model,
            self.output_dir / "best_model.pkl",
        )

        results.to_csv(
            self.output_dir / "benchmark.csv",
            index=False,
        )

        return results
