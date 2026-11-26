from pathlib import Path

import pytest

from mlops import promotion, registry


def test_rejected_candidate_does_not_promote(
    tmp_path,
    monkeypatch,
):
    candidate_model = tmp_path / "model.pkl"
    candidate_metadata = tmp_path / "metadata.json"

    candidate_model.write_bytes(
        b"candidate-model"
    )
    candidate_metadata.write_text(
        "{}",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        promotion,
        "CANDIDATE_DIR",
        tmp_path,
    )

    candidate_entry = {
        "version": "v4",
        "status": "candidate",
        "model": "LightGBM",
        "sha256": "candidate-sha",
    }

    monkeypatch.setattr(
        promotion,
        "register_candidate_model",
        lambda: candidate_entry,
    )

    evaluation = {
        "decision": "REJECT",
        "reason": (
            "Candidate does not improve pr_auc"
        ),
    }

    monkeypatch.setattr(
        promotion,
        "evaluate",
        lambda: evaluation,
    )

    def fail_if_promoted():
        raise AssertionError(
            "promote_candidate_model() "
            "must not be called for a rejected candidate."
        )

    monkeypatch.setattr(
        promotion,
        "promote_candidate_model",
        fail_if_promoted,
    )

    result = promotion.promote_candidate()

    assert result["decision"] == "REJECT"
    assert result["version"] == "v4"
    assert result["model"] == "LightGBM"
    assert result["reason"] == evaluation["reason"]


def test_missing_candidate_model_raises(
    tmp_path,
    monkeypatch,
):
    candidate_dir = tmp_path

    monkeypatch.setattr(
        promotion,
        "CANDIDATE_DIR",
        candidate_dir,
    )

    with pytest.raises(
        FileNotFoundError,
        match="Missing candidate model",
    ):
        promotion.promote_candidate()


def test_missing_candidate_metadata_raises(
    tmp_path,
    monkeypatch,
):
    candidate_model = tmp_path / "model.pkl"
    candidate_model.write_bytes(
        b"candidate-model"
    )

    monkeypatch.setattr(
        promotion,
        "CANDIDATE_DIR",
        tmp_path,
    )

    with pytest.raises(
        FileNotFoundError,
        match="Missing candidate metadata",
    ):
        promotion.promote_candidate()


def test_successful_candidate_promotion(
    tmp_path,
    monkeypatch,
):
    candidate_model = (
        tmp_path / "candidate_model.pkl"
    )
    candidate_metadata = (
        tmp_path / "candidate_metadata.json"
    )

    production_model = (
        tmp_path / "production_model.pkl"
    )
    production_metadata = (
        tmp_path / "production_metadata.json"
    )

    registry_path = (
        tmp_path / "registry.json"
    )

    candidate_model.write_bytes(
        b"new-candidate-model"
    )

    candidate_metadata.write_text(
        '{"scenario": "scenario_2", "model": "LightGBM"}',
        encoding="utf-8",
    )

    production_model.write_bytes(
        b"old-production-model"
    )

    production_metadata.write_text(
        '{"scenario": "scenario_2", "model": "Random Forest"}',
        encoding="utf-8",
    )

    candidate_sha256 = (
        registry._calculate_sha256(
            candidate_model
        )
    )

    registry_data = {
        "models": [
            {
                "version": "v1",
                "status": "production",
                "scenario": "scenario_2",
                "model": "Random Forest",
                "model_path": str(
                    production_model
                ),
                "metadata_path": str(
                    production_metadata
                ),
                "sha256": (
                    registry._calculate_sha256(
                        production_model
                    )
                ),
            },
            {
                "version": "v4",
                "status": "candidate",
                "scenario": "scenario_2",
                "model": "LightGBM",
                "model_path": str(
                    candidate_model
                ),
                "metadata_path": str(
                    candidate_metadata
                ),
                "sha256": candidate_sha256,
            },
        ],
        "production_version": "v1",
    }

    import json

    registry_path.write_text(
        json.dumps(
            registry_data,
            indent=4,
        ),
        encoding="utf-8",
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
        "REGISTRY_PATH",
        registry_path,
    )

    result = (
        promotion.promote_candidate_model()
    )

    assert result["version"] == "v4"
    assert result["status"] == "production"
    assert result["model"] == "LightGBM"

    assert (
        production_model.read_bytes()
        == b"new-candidate-model"
    )

    assert (
        production_metadata.read_text(
            encoding="utf-8"
        )
        == '{"scenario": "scenario_2", "model": "LightGBM"}'
    )

    saved = (
        registry._load_registry()
    )

    assert (
        saved["production_version"]
        == "v4"
    )

    print("\n===== SAVED REGISTRY AFTER PROMOTION =====")
    for entry in saved["models"]:
        print(
            entry["version"],
            "|",
            entry["status"],
            "|",
            entry["model"],
        )

    production_entries = [
        entry
        for entry in saved["models"]
        if entry["status"] == "production"
    ]

    archived_entries = [
        entry
        for entry in saved["models"]
        if entry["status"] == "archived"
    ]

    assert len(production_entries) == 1
    assert (
        production_entries[0]["version"]
        == "v4"
    )

    assert len(archived_entries) == 1
    assert (
        archived_entries[0]["version"]
        == "v1"
    )
