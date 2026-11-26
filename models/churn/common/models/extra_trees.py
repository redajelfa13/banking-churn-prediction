from sklearn.ensemble import ExtraTreesClassifier

from ..trainer import BaseTrainer


class ExtraTreesTrainer(BaseTrainer):

    def __init__(self, params=None):

        self.params = params or {}

        super().__init__(
            self.build_model()
        )

    def build_model(self):

        default_params = {
            "n_estimators": 300,
            "class_weight": "balanced",
            "random_state": 42,
            "n_jobs": -1,
        }

        default_params.update(
            self.params
        )

        return ExtraTreesClassifier(
            **default_params
        )

    def name(self):

        return "Extra Trees"

    def family(self):

        return "Tree Ensemble"
