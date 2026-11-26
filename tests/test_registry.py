import json

import pytest

from mlops import registry


def write_model_artifacts(tmp_path, model_name="Random Forest"):
    tmp_path.mkdir(
        parents=True,
        exist_ok=True,
    )

    model_path = tmp_path / "model.pkl"
    metadata_path = tmp_path / "metadata.json"

    model_path.write_bytes(b"test-model-content")

    metadata = {
        "scenario": "scenario_2",
        "model": model_name,
        "params": {
            "n_estimators": 10,
        },
        "test_metrics": {
            "pr_auc": 0.52,
            "f1": 0.50,
            "mcc": 0.45,
        },
    }

    metadata_path.write_text(
        json.dumps(metadata),
        encoding="utf-8",
    )

    return model_path, metadata_path


def test_load_registry_when_missing(tmp_path, monkeypatch):
    registry_path = tmp_path / "registry.json"

    monkeypatch.setattr(
        registry,
        "REGISTRY_PATH",
        registry_path,
    )

    result = registry._load_registry()

    assert result == {
        "models": [],
        "production_version": None,
    }


def test_next_version():
    registry_data = {
        "models": [
            {"version": "v1"},
            {"version": "v4"},
            {"version": "invalid"},
        ],
        "production_version": "v4",
    }

    assert registry._next_version(registry_data) == "v5"


def test_calculate_sha256(tmp_path):
    model_path = tmp_path / "model.pkl"
    model_path.write_bytes(b"test-model-content")

    digest = registry._calculate_sha256(model_path)

    assert len(digest) == 64
    assert digest == (
        "7ac5170dd6cc43d9c01a042f12b62598"
        "a301201cef596610a87c23474de63065"
    )


def test_find_by_sha256():
    registry_data = {
        "models": [
            {
                "version": "v1",
                "status": "production",
                "sha256": "abc123",
            },
            {
                "version": "v2",
                "status": "candidate",
                "sha256": "def456",
            },
        ]
    }

    production = registry._find_by_sha256(
        registry_data,
        "abc123",
        status="production",
    )

    candidate = registry._find_by_sha256(
        registry_data,
        "def456",
        status="candidate",
    )

    assert production["version"] == "v1"
    assert candidate["version"] == "v2"


def test_register_candidate_model(tmp_path, monkeypatch):
    model_path, metadata_path = write_model_artifacts(
        tmp_path,
        model_name="LightGBM",
    )

    registry_path = tmp_path / "registry.json"

    monkeypatch.setattr(
        registry,
        "CANDIDATE_MODEL_PATH",
        model_path,
    )

    monkeypatch.setattr(
        registry,
        "CANDIDATE_METADATA_PATH",
        metadata_path,
    )

    monkeypatch.setattr(
        registry,
        "REGISTRY_PATH",
        registry_path,
    )

    first = registry.register_candidate_model()

    assert first["version"] == "v1"
    assert first["status"] == "candidate"
    assert first["scenario"] == "scenario_2"
    assert first["model"] == "LightGBM"

    second = registry.register_candidate_model()

    assert second["version"] == "v1"
    assert second["sha256"] == first["sha256"]

    saved = registry._load_registry()

    assert len(saved["models"]) == 1
    assert saved["models"][0]["status"] == "candidate"


def test_register_production_model(tmp_path, monkeypatch):
    model_path, metadata_path = write_model_artifacts(
        tmp_path,
        model_name="Random Forest",
    )

    registry_path = tmp_path / "registry.json"

    monkeypatch.setattr(
        registry,
        "MODEL_PATH",
        model_path,
    )

    monkeypatch.setattr(
        registry,
        "MODEL_METADATA_PATH",
        metadata_path,
    )

    monkeypatch.setattr(
        registry,
        "REGISTRY_PATH",
        registry_path,
    )

    first = registry.register_production_model()

    assert first["version"] == "v1"
    assert first["status"] == "production"
    assert first["scenario"] == "scenario_2"
    assert first["model"] == "Random Forest"

    snapshot_model, snapshot_metadata = (
        registry._snapshot_paths("v1")
    )

    assert snapshot_model.exists()
    assert snapshot_metadata.exists()
    assert snapshot_model.read_bytes() == (
        model_path.read_bytes()
    )

    second = registry.register_production_model()

    assert second["version"] == "v1"
    assert second["sha256"] == first["sha256"]

    saved = registry._load_registry()

    assert len(saved["models"]) == 1
    assert saved["production_version"] == "v1"
    assert saved["models"][0]["status"] == "production"


def test_rollback_restores_archived_model(
    tmp_path,
    monkeypatch,
):
    production_model, production_metadata = (
        write_model_artifacts(
            tmp_path / "production",
            model_name="Random Forest",
        )
    )

    candidate_model, candidate_metadata = (
        write_model_artifacts(
            tmp_path / "candidate",
            model_name="LightGBM",
        )
    )

    registry_path = tmp_path / "registry.json"

    monkeypatch.setattr(
        registry,
        "MODEL_PATH",
        production_model,
    )

    monkeypatch.setattr(
        registry,
        "MODEL_METADATA_PATH",
        production_metadata,
    )

    monkeypatch.setattr(
        registry,
        "CANDIDATE_MODEL_PATH",
        candidate_model,
    )

    monkeypatch.setattr(
        registry,
        "CANDIDATE_METADATA_PATH",
        candidate_metadata,
    )

    monkeypatch.setattr(
        registry,
        "REGISTRY_PATH",
        registry_path,
    )

    production = registry.register_production_model()

    assert production["version"] == "v1"

    candidate = registry.register_candidate_model()

    assert candidate["version"] == "v2"

    promoted = registry.promote_candidate_model()

    assert promoted["version"] == "v2"
    assert promoted["status"] == "production"

    assert production_model.read_bytes() == (
        candidate_model.read_bytes()
    )

    restored = registry.rollback("v1")

    assert restored["version"] == "v1"
    assert restored["status"] == "production"

    assert production_model.read_bytes() == (
        b"test-model-content"
    )

    metadata = json.loads(
        production_metadata.read_text(
            encoding="utf-8"
        )
    )

    assert metadata["model"] == "Random Forest"

    saved = registry._load_registry()

    assert saved["production_version"] == "v1"

    versions = {
        entry["version"]: entry["status"]
        for entry in saved["models"]
    }

    assert versions["v1"] == "production"
    assert versions["v2"] == "archived"


def test_rollback_unknown_version(
    tmp_path,
    monkeypatch,
):
    registry_path = tmp_path / "registry.json"

    monkeypatch.setattr(
        registry,
        "REGISTRY_PATH",
        registry_path,
    )

    with pytest.raises(
        ValueError,
        match="not registered",
    ):
        registry.rollback("v99")


def test_rollback_without_snapshot(
    tmp_path,
    monkeypatch,
):
    registry_path = tmp_path / "registry.json"

    registry_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    registry_path.write_text(
        json.dumps(
            {
                "models": [
                    {
                        "version": "v1",
                        "status": "archived",
                        "sha256": "abc123",
                    }
                ],
                "production_version": None,
            }
        ),
        encoding="utf-8",
    )

    monkeypatch.setattr(
        registry,
        "REGISTRY_PATH",
        registry_path,
    )

    with pytest.raises(
        FileNotFoundError,
        match="Missing model snapshot",
    ):
        registry.rollback("v1")
