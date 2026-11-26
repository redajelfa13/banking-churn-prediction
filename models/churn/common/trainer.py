from abc import ABC, abstractmethod


class BaseTrainer(ABC):

    def __init__(self, model):
        self.model = model

    def fit(self, x_train, y_train):

        self.model.fit(
            x_train,
            y_train,
        )

        return self.model

    def predict(self, x):

        return self.model.predict(x)

    def predict_proba(self, x):

        if hasattr(self.model, "predict_proba"):
            return self.model.predict_proba(x)

        raise NotImplementedError(
            f"{self.name()} does not support predict_proba()."
        )


    def get_model(self):

        return self.model

    @abstractmethod
    def build_model(self):
        pass


    @abstractmethod
    def name(self):
        pass


    def family(self):

        return "Unknown"
