from sklearn.ensemble import (
    RandomForestClassifier,
    ExtraTreesClassifier,
)

from lightgbm import LGBMClassifier
from xgboost import XGBClassifier


RANDOM_STATE = 42


def random_forest_builder(trial):

    return RandomForestClassifier(
        n_estimators=trial.suggest_int(
            "n_estimators",
            150,
            500,
        ),
        max_depth=trial.suggest_int(
            "max_depth",
            5,
            30,
        ),
        min_samples_split=trial.suggest_int(
            "min_samples_split",
            2,
            20,
        ),
        min_samples_leaf=trial.suggest_int(
            "min_samples_leaf",
            1,
            10,
        ),
        max_features=trial.suggest_categorical(
            "max_features",
            ["sqrt", "log2"],
        ),
        class_weight="balanced",
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )


def extra_trees_builder(trial):

    return ExtraTreesClassifier(
        n_estimators=trial.suggest_int(
            "n_estimators",
            150,
            500,
        ),
        max_depth=trial.suggest_int(
            "max_depth",
            5,
            30,
        ),
        min_samples_split=trial.suggest_int(
            "min_samples_split",
            2,
            20,
        ),
        min_samples_leaf=trial.suggest_int(
            "min_samples_leaf",
            1,
            10,
        ),
        max_features=trial.suggest_categorical(
            "max_features",
            ["sqrt", "log2"],
        ),
        class_weight="balanced",
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )


def lightgbm_builder(trial):

    return LGBMClassifier(
        n_estimators=trial.suggest_int(
            "n_estimators",
            150,
            500,
        ),
        learning_rate=trial.suggest_float(
            "learning_rate",
            0.01,
            0.15,
        ),
        num_leaves=trial.suggest_int(
            "num_leaves",
            16,
            128,
        ),
        max_depth=trial.suggest_int(
            "max_depth",
            3,
            12,
        ),
        min_child_samples=trial.suggest_int(
            "min_child_samples",
            10,
            100,
        ),
        subsample=trial.suggest_float(
            "subsample",
            0.6,
            1.0,
        ),
        colsample_bytree=trial.suggest_float(
            "colsample_bytree",
            0.6,
            1.0,
        ),
        reg_alpha=trial.suggest_float(
            "reg_alpha",
            0.0,
            5.0,
        ),
        reg_lambda=trial.suggest_float(
            "reg_lambda",
            0.0,
            5.0,
        ),
        random_state=RANDOM_STATE,
        n_jobs=-1,
        verbose=-1,
    )


def xgboost_builder(trial):

    return XGBClassifier(
        n_estimators=trial.suggest_int(
            "n_estimators",
            150,
            500,
        ),
        learning_rate=trial.suggest_float(
            "learning_rate",
            0.01,
            0.15,
        ),
        max_depth=trial.suggest_int(
            "max_depth",
            3,
            10,
        ),
        min_child_weight=trial.suggest_int(
            "min_child_weight",
            1,
            10,
        ),
        gamma=trial.suggest_float(
            "gamma",
            0.0,
            5.0,
        ),
        subsample=trial.suggest_float(
            "subsample",
            0.6,
            1.0,
        ),
        colsample_bytree=trial.suggest_float(
            "colsample_bytree",
            0.6,
            1.0,
        ),
        reg_alpha=trial.suggest_float(
            "reg_alpha",
            0.0,
            5.0,
        ),
        reg_lambda=trial.suggest_float(
            "reg_lambda",
            0.0,
            5.0,
        ),
        random_state=RANDOM_STATE,
        n_jobs=-1,
        eval_metric="logloss",
    )


MODEL_BUILDERS = {
    "Random Forest": random_forest_builder,
    "Extra Trees": extra_trees_builder,
    "LightGBM": lightgbm_builder,
    "XGBoost": xgboost_builder,
}
