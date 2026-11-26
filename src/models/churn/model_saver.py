from pathlib import Path
import joblib


MODEL_DIR = Path("outputs/models")
MODEL_PATH = MODEL_DIR / "best_model.pkl"


class ModelSaver:

    def __init__(self):
        MODEL_DIR.mkdir(parents=True, exist_ok=True)

    def save(self, model):
        joblib.dump(model, MODEL_PATH)
        return MODEL_PATH
