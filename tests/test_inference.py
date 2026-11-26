import numpy as np
import pandas as pd
import pytest

from inference.predictor import (
    load_production_entry,
    prepare_model_features,
    predict_model,
)


class FakeModel:
    feature_names_in_ = np.array(
        [
            "feature_a",
            "feature_b",
        ]
    )

    def predict_proba(self, X):
        assert list(X.columns) == [
            "feature_a",
            "feature_b",
        ]

        return np.array(
            [
                [0.80, 0.20],
                [0.40, 0.60],
                [0.55, 0.45],
            ]
        )


def test_load_production_entry(monkeypatch):
    entry = {
        "version": "v1",
        "status": "production",
        "scenario": "scenario_2",
        "model": "Random Forest",
    }

    monkeypatch.setattr(
        "inference.predictor.get_production_model",
        lambda: entry,
    )

    production = load_production_entry()

    assert production == entry


def test_load_production_entry_without_registry(monkeypatch):
    monkeypatch.setattr(
        "inference.predictor.get_production_model",
        lambda: None,
    )

    with pytest.raises(ValueError):
        load_production_entry()


def test_prepare_model_features():
    model = FakeModel()

    df = pd.DataFrame(
        {
            "id_client": [
                "CLI001",
                "CLI002",
            ],
            "feature_b": [
                2.0,
                3.0,
            ],
            "feature_a": [
                1.0,
                4.0,
            ],
            "extra_feature": [
                100,
                200,
            ],
        }
    )

    X = prepare_model_features(
        model,
        df,
    )

    assert list(X.columns) == [
        "feature_a",
        "feature_b",
    ]

    assert len(X) == 2


def test_prepare_model_features_missing_feature():
    model = FakeModel()

    df = pd.DataFrame(
        {
            "feature_a": [
                1.0,
            ],
        }
    )

    with pytest.raises(
        KeyError,
        match="Missing model features",
    ):
        prepare_model_features(
            model,
            df,
        )


def test_prepare_model_features_missing_values():
    model = FakeModel()

    df = pd.DataFrame(
        {
            "feature_a": [
                1.0,
            ],
            "feature_b": [
                np.nan,
            ],
        }
    )

    with pytest.raises(
        ValueError,
        match="missing values",
    ):
        prepare_model_features(
            model,
            df,
        )


def test_predict_model_applies_threshold():
    model = FakeModel()

    X = pd.DataFrame(
        {
            "feature_a": [
                1.0,
                2.0,
                3.0,
            ],
            "feature_b": [
                4.0,
                5.0,
                6.0,
            ],
        }
    )

    probabilities, predictions = (
        predict_model(
            model,
            X,
            threshold=0.50,
        )
    )

    assert probabilities.tolist() == [
        0.20,
        0.60,
        0.45,
    ]

    assert predictions.tolist() == [
        0,
        1,
        0,
    ]


def test_predict_model_threshold_boundary():
    model = FakeModel()

    X = pd.DataFrame(
        {
            "feature_a": [
                1.0,
                2.0,
                3.0,
            ],
            "feature_b": [
                4.0,
                5.0,
                6.0,
            ],
        }
    )

    _, predictions = (
        predict_model(
            model,
            X,
            threshold=0.60,
        )
    )

    assert predictions.tolist() == [
        0,
        1,
        0,
    ]
