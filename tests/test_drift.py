import json

import joblib
import numpy as np
import pandas as pd
import pytest

from mlops import drift


class DummyModel:
    feature_names_in_ = np.array(
        ["feature_a", "feature_b"]
    )

    def predict_proba(self, X):
        values = X["feature_a"].to_numpy(
            dtype=float
        )

        probabilities = np.clip(
            values / 10.0,
            0.01,
            0.99,
        )

        return np.column_stack(
            [
                1.0 - probabilities,
                probabilities,
            ]
        )


def test_load_model_features_missing_model(
    tmp_path,
):
    model_path = (
        tmp_path / "model.pkl"
    )

    with pytest.raises(
        FileNotFoundError,
        match="Missing production model",
    ):
        drift.load_model_features(
            model_path
        )


def test_load_model_features_missing_attribute(
    tmp_path,
):
    model_path = (
        tmp_path / "model.pkl"
    )

    joblib.dump(
        object(),
        model_path,
    )

    with pytest.raises(
        AttributeError,
        match="feature_names_in_",
    ):
        drift.load_model_features(
            model_path
        )


def test_load_threshold_missing_metadata(
    tmp_path,
):
    metadata_path = (
        tmp_path / "metadata.json"
    )

    with pytest.raises(
        FileNotFoundError,
        match="Missing model metadata",
    ):
        drift.load_threshold(
            metadata_path
        )


def test_load_feature_data_missing_file(
    tmp_path,
):
    path = (
        tmp_path / "features.parquet"
    )

    with pytest.raises(
        FileNotFoundError,
        match="Missing feature dataset",
    ):
        drift.load_feature_data(path)


def test_validate_features_missing_columns():
    reference = pd.DataFrame(
        {
            "feature_a": [1, 2, 3],
        }
    )

    current = pd.DataFrame(
        {
            "feature_a": [1, 2, 3],
        }
    )

    with pytest.raises(
        ValueError,
        match="missing model features",
    ):
        drift.validate_features(
            reference,
            current,
            ["feature_a", "feature_b"],
        )


def test_calculate_psi_identical_data():
    values = np.arange(
        1,
        101,
        dtype=float,
    )

    psi = drift.calculate_psi(
        values,
        values,
    )

    assert psi == pytest.approx(
        0.0,
        abs=1e-10,
    )


def test_calculate_psi_detects_distribution_change():
    reference = np.arange(
        1,
        101,
        dtype=float,
    )

    current = np.arange(
        900,
        1000,
        dtype=float,
    )

    psi = drift.calculate_psi(
        reference,
        current,
    )

    assert psi > 0.0


def test_calculate_prediction_drift():
    model = DummyModel()

    reference = pd.DataFrame(
        {
            "feature_a": [1, 2, 3, 4],
            "feature_b": [0, 0, 0, 0],
        }
    )

    current = pd.DataFrame(
        {
            "feature_a": [7, 8, 9, 10],
            "feature_b": [0, 0, 0, 0],
        }
    )

    result = drift.calculate_prediction_drift(
        model,
        reference,
        current,
        [
            "feature_a",
            "feature_b",
        ],
        threshold=0.5,
    )

    assert result["psi"] > 0.0

    assert (
        result["current_mean_probability"]
        > result["reference_mean_probability"]
    )

    assert (
        result["reference_churn_rate"]
        < result["current_churn_rate"]
    )

    assert result["threshold"] == 0.5


def test_run_drift_monitoring(
    tmp_path,
    monkeypatch,
):
    model_path = (
        tmp_path / "model.pkl"
    )

    metadata_path = (
        tmp_path / "metadata.json"
    )

    reference_path = (
        tmp_path / "reference.parquet"
    )

    current_path = (
        tmp_path / "current.parquet"
    )

    drift_dir = (
        tmp_path / "drift"
    )

    model = DummyModel()

    joblib.dump(
        model,
        model_path,
    )

    metadata_path.write_text(
        json.dumps(
            {
                "scenario": "scenario_2",
                "model": "Random Forest",
                "test_metrics": {
                    "threshold": 0.5,
                },
            }
        ),
        encoding="utf-8",
    )

    reference = pd.DataFrame(
        {
            "feature_a": np.arange(
                1,
                101,
                dtype=float,
            ),
            "feature_b": np.zeros(100),
        }
    )

    current = pd.DataFrame(
        {
            "feature_a": np.arange(
                1,
                101,
                dtype=float,
            ),
            "feature_b": np.zeros(100),
        }
    )

    reference.to_parquet(
        reference_path,
        index=False,
    )

    current.to_parquet(
        current_path,
        index=False,
    )

    monkeypatch.setattr(
        drift,
        "get_production_model",
        lambda: {
            "version": "v-test",
            "model": "Random Forest",
            "model_path": str(
                model_path
            ),
            "metadata_path": str(
                metadata_path
            ),
        },
    )

    monkeypatch.setattr(
        drift,
        "REFERENCE_FEATURES_PATH",
        reference_path,
    )

    monkeypatch.setattr(
        drift,
        "CURRENT_FEATURES_PATH",
        current_path,
    )

    monkeypatch.setattr(
        drift,
        "DRIFT_DIR",
        drift_dir,
    )

    result = drift.run()

    assert (
        result["production_version"]
        == "v-test"
    )

    assert (
        result["production_model"]
        == "Random Forest"
    )

    assert (
        result["reference_rows"]
        == 100
    )

    assert (
        result["current_rows"]
        == 100
    )

    assert (
        result["features_checked"]
        == 2
    )

    assert (
        result["drift_detected"]
        is False
    )

    assert (
        drift_dir
        / "feature_drift.csv"
    ).exists()

    assert (
        drift_dir
        / "drift_summary.json"
    ).exists()
