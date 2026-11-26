import pandas as pd
from src.models.churn.data_loader import FeatureLoader
from src.models.churn.model_factory import ModelFactory
from src.models.churn.evaluator import ModelEvaluator
from src.models.churn.results_manager import ResultsManager
from src.models.churn.evaluator import ModelEvaluator
from src.models.churn.model_selector import ModelSelector
from src.models.churn.model_trainer import ModelTrainer
from src.models.churn.model_saver import ModelSaver
"""training/loading/creating and evaluation"""
FEATURE_PATH = "outputs/features/features.parquet"


class ChurnTrainer:

    def __init__(self):
        self.loader = FeatureLoader()
        self.models = {}
        self.results_manager = ResultsManager()
        

    def load_data(self):
        self.loader.load()
        self.x , self.y = self .loader.get_features_target()
        return self.x , self.y

    def split_data(self):

        return self.loader.split_data()
        

    def build_models(self):

        from src.models.churn.model_factory import ModelFactory

        factory = ModelFactory(self.y)

        self.models = factory.build_models()

        return self.models

    def evaluate(self):

        x_train, x_test, y_train, y_test = self.split_data()

        evaluator = ModelEvaluator()

        for name, model in self.models.items():

            print(f"Training {name}...")

            metrics = evaluator.evaluate(
                model=model,
                X_train=x_train,
                y_train=y_train,
            )

            self.results_manager.add_result(
                model_name=name,
                metrics=metrics,
            )

            print(metrics)

        return self.results_manager.get_results()
def main():

    trainer = ChurnTrainer()

    trainer.load_data()

    trainer.build_models()

    results = trainer.evaluate()
    selector = ModelSelector(results)
    best_model_name, best_metrics = selector.select_best_model()
    model_trainer = ModelTrainer()

    X_train, X_test, y_train, y_test = trainer.split_data()
    best_model = model_trainer.train(
    model=trainer.models[best_model_name],
    X_train=X_train,
    y_train=y_train,
)
    model_saver = ModelSaver()
    saved_path = model_saver.save(best_model)
    print("\nFINAL RESULTS")
    for model, metrics in results.items():
        print(model, metrics)
    print("\nBEST MODEL")
    print(best_model_name)
    print(best_metrics)
    print(type(best_model).__name__)
    print("\nMODEL SAVED")
    print(saved_path)

if __name__ == "__main__":
    main()
