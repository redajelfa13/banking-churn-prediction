import numpy as np

from .metrics import calculate_metrics


class ClassificationEvaluator:

    @staticmethod
    def evaluate(model, x, y):

        if hasattr(model, "predict_proba"):

            y_proba = model.predict_proba(x)[:, 1]

        else:

            y_proba = model.decision_function(x)

        best_threshold = 0.5
        best_f1 = -1

        for threshold in np.arange(
            0.05,
            0.51,
            0.01,
        ):

            y_pred = (
                y_proba >= threshold
            ).astype(int)

            metrics = calculate_metrics(
                y_true=y,
                y_pred=y_pred,
                y_proba=y_proba,
            )

            if metrics["f1"] > best_f1:

                best_f1 = metrics["f1"]
                best_threshold = threshold

        final_pred = (
            y_proba >= best_threshold
        ).astype(int)

        results = calculate_metrics(
            y_true=y,
            y_pred=final_pred,
            y_proba=y_proba,
        )

        results["threshold"] = round(
            float(best_threshold),
            2,
        )

        return results
