from xgboost import XGBClassifier

from ..trainer import BaseTrainer


class XGBoostTrainer(BaseTrainer):

    def __init__(self, params=None):

        self.params = params or {}

        super().__init__(
            self.build_model()
        )

    def build_model(self):

        default_params = {
            "n_estimators": 300,
            "learning_rate": 0.05,
            "max_depth": 6,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "random_state": 42,
            "eval_metric": "logloss",
            "n_jobs": -1,
        }

        default_params.update(
            self.params
        )

        return XGBClassifier(
            **default_params
        )

    def name(self):

        return "XGBoost"

    def family(self):

        return "Gradient Boosting"
