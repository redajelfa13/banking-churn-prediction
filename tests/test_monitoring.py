import json

import pandas as pd
import pytest

from mlops import monitoring


def write_predictions(path):
    dataframe = pd.DataFrame(
        {
            "id_client": [1, 2, 3, 4],
            "churn_probability": [
                0.10,
                0.80,
                0.60,
                0.20,
            ],
            "churn_prediction": [
                0,
                1,
                1,
                0,
            ],
        }
    )

    dataframe.to_csv(
        path,
        index=False,
    )


def write_metadata(path):
    metadata = {
        "scenario": "scenario_2",
        "model": "Random Forest",
        "test_metrics": {
            "threshold": 0.49,
            "pr_auc": 0.52,
            "f1": 0.50,
            "mcc": 0.45,
        },
    }

    path.write_text(
        json.dumps(metadata),
        encoding="utf-8",
    )


def test_load_predictions_missing_file(
    tmp_path,
    monkeypatch,
):
    predictions_path = (
        tmp_path / "missing.csv"
    )

    monkeypatch.setattr(
        monitoring,
        "PREDICTIONS_PATH",
        predictions_path,
    )

    with pytest.raises(
        FileNotFoundError,
        match="Missing predictions",
    ):
        monitoring.load_predictions()


def test_load_predictions_missing_columns(
    tmp_path,
    monkeypatch,
):
    predictions_path = (
        tmp_path / "predictions.csv"
    )

    dataframe = pd.DataFrame(
        {
            "id_client": [1],
            "churn_probability": [0.5],
        }
    )

    dataframe.to_csv(
        predictions_path,
        index=False,
    )

    monkeypatch.setattr(
        monitoring,
        "PREDICTIONS_PATH",
        predictions_path,
    )

    with pytest.raises(
        ValueError,
        match="Missing prediction columns",
    ):
        monitoring.load_predictions()


def test_load_predictions_success(
    tmp_path,
    monkeypatch,
):
    predictions_path = (
        tmp_path / "predictions.csv"
    )

    write_predictions(
        predictions_path
    )

    monkeypatch.setattr(
        monitoring,
        "PREDICTIONS_PATH",
        predictions_path,
    )

    result = (
        monitoring.load_predictions()
    )

    assert len(result) == 4
    assert set(
        result.columns
    ) == {
        "id_client",
        "churn_probability",
        "churn_prediction",
    }


def test_load_model_metadata_missing_file(
    tmp_path,
    monkeypatch,
):
    metadata_path = (
        tmp_path / "missing.json"
    )

    monkeypatch.setattr(
        monitoring,
        "MODEL_METADATA_PATH",
        metadata_path,
    )

    with pytest.raises(
        FileNotFoundError,
        match="Missing model metadata",
    ):
        monitoring.load_model_metadata()


def test_run_monitoring(
    tmp_path,
    monkeypatch,
):
    predictions_path = (
        tmp_path / "predictions.csv"
    )

    metadata_path = (
        tmp_path / "metadata.json"
    )

    runs_dir = (
        tmp_path / "runs"
    )

    write_predictions(
        predictions_path
    )

    write_metadata(
        metadata_path
    )

    monkeypatch.setattr(
        monitoring,
        "PREDICTIONS_PATH",
        predictions_path,
    )

    monkeypatch.setattr(
        monitoring,
        "MODEL_METADATA_PATH",
        metadata_path,
    )

    monkeypatch.setattr(
        monitoring,
        "RUNS_DIR",
        runs_dir,
    )

    result = monitoring.run()

    assert result["model"]["scenario"] == (
        "scenario_2"
    )

    assert result["model"]["model"] == (
        "Random Forest"
    )

    assert result["model"]["threshold"] == 0.49

    assert result["inference"]["total_clients"] == 4
    assert result["inference"]["predicted_churn"] == 2
    assert result["inference"]["predicted_non_churn"] == 2
    assert result["inference"]["predicted_churn_rate"] == 0.5

    assert result["inference"][
        "mean_churn_probability"
    ] == pytest.approx(0.425)

    assert result["inference"][
        "median_churn_probability"
    ] == pytest.approx(0.4)

    assert result["inference"][
        "min_churn_probability"
    ] == pytest.approx(0.1)

    assert result["inference"][
        "max_churn_probability"
    ] == pytest.approx(0.8)

    output_files = list(
        runs_dir.glob(
            "monitoring_*.json"
        )
    )

    assert len(output_files) == 1

    saved = json.loads(
        output_files[0].read_text(
            encoding="utf-8"
        )
    )

    assert saved == result
