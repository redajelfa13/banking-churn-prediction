from sklearn.ensemble import RandomForestClassifier

from ..trainer import BaseTrainer


class RandomForestTrainer(BaseTrainer):

    def __init__(self, params=None):

        self.params = params or {}

        super().__init__(
            self.build_model()
        )

    def build_model(self):

        default_params = {
            "n_estimators": 300,
            "max_depth": None,
            "class_weight": "balanced",
            "random_state": 42,
            "n_jobs": -1,
        }

        default_params.update(self.params)

        return RandomForestClassifier(
            **default_params
        )

    def name(self):

        return "Random Forest"

    def family(self):

        return "Tree Ensemble"
