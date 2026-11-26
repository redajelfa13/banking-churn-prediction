from sklearn.model_selection import (
    StratifiedKFold,
    cross_validate,
)

from sklearn.metrics import (
    make_scorer,
    f1_score,
    precision_score,
    recall_score,
    accuracy_score,
)


class ModelEvaluator:

    def __init__(self):

        self.cv = StratifiedKFold(
            n_splits=5,
            shuffle=True,
            random_state=42,
        )

        self.scoring = {

            "f1": make_scorer(
                f1_score,
            ),

            "roc_auc": "roc_auc",

            "pr_auc": "average_precision",

            "precision": make_scorer(
                precision_score,
                zero_division=0,
            ),

            "recall": make_scorer(
                recall_score,
            ),

            "accuracy": make_scorer(
                accuracy_score,
            ),
        }

    def evaluate(
        self,
        model,
        X_train,
        y_train,
    ):

        scores = cross_validate(
            model,
            X_train,
            y_train,
            cv=self.cv,
            scoring=self.scoring,
            return_train_score=False,
            n_jobs=-1,
        )

        return {

            "f1": scores["test_f1"].mean(),

            "roc_auc": scores["test_roc_auc"].mean(),

            "precision": scores["test_precision"].mean(),

            "recall": scores["test_recall"].mean(),

            "pr_auc": scores["test_pr_auc"].mean(),

            "accuracy": scores["test_accuracy"].mean(),
        }
