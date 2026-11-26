import joblib
import pandas as pd


class ChurnInference:

    def __init__(self, model_path="outputs/models/best_model.pkl"):
        self.model_path = model_path
        self.model = None

    def load_model(self):
        self.model = joblib.load(self.model_path)
        return self.model

    def predict(self, X):
        if self.model is None:
            self.load_model()

        return self.model.predict(X)

    def predict_proba(self, X):
        if self.model is None:
            self.load_model()

        return self.model.predict_proba(X)
    def predict_with_score(self, X):

        if self.model is None:
            self.load_model()

        predictions = self.model.predict(X)

        probabilities = self.model.predict_proba(X)[:, 1]

        results = pd.DataFrame({
            "prediction": predictions,
            "churn_probability": probabilities
        })

        results["risk_level"] = results["churn_probability"].apply(
            lambda x:
                "HIGH" if x >= 0.7
                else "MEDIUM" if x >= 0.4
                else "LOW"
        )

        return results