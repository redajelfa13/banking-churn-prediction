import optuna

from sklearn.base import clone
from sklearn.metrics import average_precision_score
from sklearn.model_selection import StratifiedKFold

from lightgbm import LGBMClassifier
from xgboost import XGBClassifier


RANDOM_STATE = 42


class OptunaTuner:

    def __init__(
        self,
        model_builder,
        n_trials=20,
        cv_folds=3,
    ):
        self.model_builder = model_builder
        self.n_trials = n_trials
        self.cv_folds = cv_folds

    def optimize(
        self,
        X,
        y,
    ):

        cv = StratifiedKFold(
            n_splits=self.cv_folds,
            shuffle=True,
            random_state=RANDOM_STATE,
        )

        def objective(trial):

            model = self.model_builder(trial)

            fold_scores = []

            for fold, (train_idx, valid_idx) in enumerate(
                cv.split(X, y)
            ):

                estimator = clone(model)

                X_train = X.iloc[train_idx]
                X_valid = X.iloc[valid_idx]

                y_train = y.iloc[train_idx]
                y_valid = y.iloc[valid_idx]

                if isinstance(
                    estimator,
                    (LGBMClassifier, XGBClassifier),
                ):

                    estimator.fit(
                        X_train,
                        y_train,
                        eval_set=[
                            (
                                X_valid,
                                y_valid,
                            )
                        ],
                        eval_metric="logloss",
                        callbacks=[],
                    )

                else:

                    estimator.fit(
                        X_train,
                        y_train,
                    )

                if hasattr(
                    estimator,
                    "predict_proba",
                ):

                    y_proba = (
                        estimator
                        .predict_proba(X_valid)[:, 1]
                    )

                else:

                    y_proba = (
                        estimator
                        .decision_function(X_valid)
                    )

                score = average_precision_score(
                    y_valid,
                    y_proba,
                )

                fold_scores.append(score)

                trial.report(
                    score,
                    step=fold,
                )

                if trial.should_prune():
                    raise optuna.TrialPruned()

            return sum(fold_scores) / len(fold_scores)

        study = optuna.create_study(
            direction="maximize",
            sampler=optuna.samplers.TPESampler(
                seed=RANDOM_STATE,
            ),
            pruner=optuna.pruners.MedianPruner(
                n_startup_trials=5,
                n_warmup_steps=1,
            ),
        )

        study.optimize(
            objective,
            n_trials=self.n_trials,
        )

        return {
            "best_pr_auc": study.best_value,
            "best_params": study.best_params,
        }
