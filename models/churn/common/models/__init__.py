from .logistic_regression import LogisticRegressionTrainer
from .random_forest import RandomForestTrainer
from .extra_trees import ExtraTreesTrainer
from .xgboost import XGBoostTrainer
from .lightgbm import LightGBMTrainer


ALL_MODELS = [
    LogisticRegressionTrainer,
    RandomForestTrainer,
    ExtraTreesTrainer,
    XGBoostTrainer,
    LightGBMTrainer,
]