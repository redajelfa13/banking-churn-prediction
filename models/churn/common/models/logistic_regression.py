from sklearn.linear_model import LogisticRegression

from ..trainer import BaseTrainer


class LogisticRegressionTrainer(BaseTrainer):

    def __init__(self, params=None):

        self.params = params or {}

        super().__init__(
            self.build_model()
        )

    def build_model(self):

        default_params = {
            "random_state": 42,
            "max_iter": 1000,
            "class_weight": "balanced",
        }

        default_params.update(
            self.params
        )

        return LogisticRegression(
            **default_params
        )

    def family(self):

        return "Linear Models"

    def name(self):

        return "Logistic Regression"
