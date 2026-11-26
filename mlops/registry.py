from datetime import datetime, timezone
from hashlib import sha256
import json
import shutil

from mlops.config import (
    MODEL_METADATA_PATH,
    MODEL_PATH,
    MLOPS_ARTIFACTS_DIR,
    PROJECT_ROOT,
)

REGISTRY_PATH = (
    MLOPS_ARTIFACTS_DIR
    / "registry"
    / "model_registry.json"
)

CANDIDATE_MODEL_PATH = (
    PROJECT_ROOT
    / "models"
    / "churn"
    / "artifacts"
    / "candidate"
    / "model.pkl"
)

CANDIDATE_METADATA_PATH = (
    PROJECT_ROOT
    / "models"
    / "churn"
    / "artifacts"
    / "candidate"
    / "metadata.json"
)


def _load_registry():
    if not REGISTRY_PATH.exists():
        return {
            "models": [],
            "production_version": None,
        }

    with open(
        REGISTRY_PATH,
        "r",
        encoding="utf-8",
    ) as file:
        return json.load(file)


def _save_registry(registry):
    REGISTRY_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(
        REGISTRY_PATH,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            registry,
            file,
            indent=4,
        )


def _calculate_sha256(path):
    digest = sha256()

    with open(path, "rb") as file:
        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b"",
        ):
            digest.update(chunk)

    return digest.hexdigest()


def _load_metadata(path):
    if not path.exists():
        raise FileNotFoundError(
            f"Missing model metadata: {path}"
        )

    with open(
        path,
        "r",
        encoding="utf-8",
    ) as file:
        return json.load(file)


def _next_version(registry):
    if not registry["models"]:
        return "v1"

    versions = []

    for entry in registry["models"]:
        version = entry["version"]

        if version.startswith("v"):
            try:
                versions.append(
                    int(version[1:])
                )
            except ValueError:
                pass

    if not versions:
        return "v1"

    return f"v{max(versions) + 1}"


def _find_by_sha256(
    registry,
    model_sha256,
    status=None,
):
    for entry in registry["models"]:
        if entry.get("sha256") != model_sha256:
            continue

        if status is not None:
            if entry.get("status") != status:
                continue

        return entry

    return None


def _build_model_entry(
    version,
    status,
    model_path,
    metadata_path,
):
    metadata = _load_metadata(
        metadata_path
    )

    return {
        "version": version,
        "status": status,
        "registered_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "scenario": metadata["scenario"],
        "model": metadata["model"],
        "params": metadata.get(
            "params",
            {},
        ),
        "model_path": str(
            model_path
        ),
        "metadata_path": str(
            metadata_path
        ),
        "sha256": _calculate_sha256(
            model_path
        ),
        "metrics": metadata.get(
            "test_metrics",
            {},
        ),
    }


def _snapshot_paths(version):
    snapshot_dir = (
        REGISTRY_PATH.parent
        / "models"
        / version
    )

    return (
        snapshot_dir / "model.pkl",
        snapshot_dir / "metadata.json",
    )


def _snapshot_model(
    version,
    model_path,
    metadata_path,
):
    if not model_path.exists():
        raise FileNotFoundError(
            f"Missing model artifact: {model_path}"
        )

    if not metadata_path.exists():
        raise FileNotFoundError(
            f"Missing model metadata: {metadata_path}"
        )

    snapshot_model_path, snapshot_metadata_path = (
        _snapshot_paths(version)
    )

    snapshot_model_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    shutil.copy2(
        model_path,
        snapshot_model_path,
    )

    shutil.copy2(
        metadata_path,
        snapshot_metadata_path,
    )

    return (
        snapshot_model_path,
        snapshot_metadata_path,
    )


def _get_model_entry(
    registry,
    version,
):
    for entry in registry["models"]:
        if entry["version"] == version:
            return entry

    return None


def register_production_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Missing production model: {MODEL_PATH}"
        )

    if not MODEL_METADATA_PATH.exists():
        raise FileNotFoundError(
            f"Missing production metadata: "
            f"{MODEL_METADATA_PATH}"
        )

    registry = _load_registry()

    model_sha256 = _calculate_sha256(
        MODEL_PATH
    )

    existing = _find_by_sha256(
        registry,
        model_sha256,
        status="production",
    )

    if existing is not None:
        _snapshot_model(
            existing["version"],
            MODEL_PATH,
            MODEL_METADATA_PATH,
        )
        return existing

    version = _next_version(registry)

    model_entry = _build_model_entry(
        version=version,
        status="production",
        model_path=MODEL_PATH,
        metadata_path=MODEL_METADATA_PATH,
    )

    for entry in registry["models"]:
        if entry["status"] == "production":
            entry["status"] = "archived"

    _snapshot_model(
        version,
        MODEL_PATH,
        MODEL_METADATA_PATH,
    )

    registry["models"].append(
        model_entry
    )

    registry["production_version"] = version

    _save_registry(registry)

    return model_entry


def register_candidate_model():
    if not CANDIDATE_MODEL_PATH.exists():
        raise FileNotFoundError(
            "Missing candidate model: "
            f"{CANDIDATE_MODEL_PATH}"
        )

    if not CANDIDATE_METADATA_PATH.exists():
        raise FileNotFoundError(
            "Missing candidate metadata: "
            f"{CANDIDATE_METADATA_PATH}"
        )

    registry = _load_registry()

    model_sha256 = _calculate_sha256(
        CANDIDATE_MODEL_PATH
    )

    existing = _find_by_sha256(
        registry,
        model_sha256,
        status="candidate",
    )

    if existing is not None:
        return existing

    version = _next_version(registry)

    model_entry = _build_model_entry(
        version=version,
        status="candidate",
        model_path=CANDIDATE_MODEL_PATH,
        metadata_path=CANDIDATE_METADATA_PATH,
    )

    _snapshot_model(
        version,
        CANDIDATE_MODEL_PATH,
        CANDIDATE_METADATA_PATH,
    )

    for entry in registry["models"]:
        if entry["status"] == "candidate":
            entry["status"] = "archived"

    registry["models"].append(
        model_entry
    )

    _save_registry(registry)

    return model_entry


def promote_candidate_model():
    registry = _load_registry()

    if not CANDIDATE_MODEL_PATH.exists():
        raise FileNotFoundError(
            "Missing candidate model: "
            f"{CANDIDATE_MODEL_PATH}"
        )

    if not CANDIDATE_METADATA_PATH.exists():
        raise FileNotFoundError(
            "Missing candidate metadata: "
            f"{CANDIDATE_METADATA_PATH}"
        )

    candidate_sha256 = _calculate_sha256(
        CANDIDATE_MODEL_PATH
    )

    candidate = _find_by_sha256(
        registry,
        candidate_sha256,
        status="candidate",
    )

    if candidate is None:
        raise ValueError(
            "Candidate model is not registered."
        )

    current_production = None

    production_version = registry.get(
        "production_version"
    )

    if production_version is not None:
        current_production = _get_model_entry(
            registry,
            production_version,
        )

    if current_production is not None:
        _snapshot_model(
            current_production["version"],
            MODEL_PATH,
            MODEL_METADATA_PATH,
        )

        current_production["status"] = "archived"

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    shutil.copy2(
        CANDIDATE_MODEL_PATH,
        MODEL_PATH,
    )

    shutil.copy2(
        CANDIDATE_METADATA_PATH,
        MODEL_METADATA_PATH,
    )

    candidate["status"] = "production"
    candidate["model_path"] = str(
        MODEL_PATH
    )
    candidate["metadata_path"] = str(
        MODEL_METADATA_PATH
    )

    _snapshot_model(
        candidate["version"],
        MODEL_PATH,
        MODEL_METADATA_PATH,
    )

    registry["production_version"] = (
        candidate["version"]
    )

    _save_registry(registry)

    return candidate


def rollback(version):
    registry = _load_registry()

    target = _get_model_entry(
        registry,
        version,
    )

    if target is None:
        raise ValueError(
            f"Model version is not registered: {version}"
        )

    if target["status"] == "production":
        return target

    snapshot_model_path, snapshot_metadata_path = (
        _snapshot_paths(version)
    )

    if not snapshot_model_path.exists():
        raise FileNotFoundError(
            "Missing model snapshot for "
            f"{version}: {snapshot_model_path}"
        )

    if not snapshot_metadata_path.exists():
        raise FileNotFoundError(
            "Missing metadata snapshot for "
            f"{version}: {snapshot_metadata_path}"
        )

    current_production = None

    production_version = registry.get(
        "production_version"
    )

    if production_version is not None:
        current_production = _get_model_entry(
            registry,
            production_version,
        )

    if current_production is not None:
        current_production["status"] = "archived"

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    shutil.copy2(
        snapshot_model_path,
        MODEL_PATH,
    )

    shutil.copy2(
        snapshot_metadata_path,
        MODEL_METADATA_PATH,
    )

    target["status"] = "production"
    target["model_path"] = str(
        MODEL_PATH
    )
    target["metadata_path"] = str(
        MODEL_METADATA_PATH
    )

    registry["production_version"] = version

    _save_registry(registry)

    return target


def get_production_model():
    registry = _load_registry()

    production_version = registry.get(
        "production_version"
    )

    if production_version is None:
        return None

    for entry in registry["models"]:
        if (
            entry["version"]
            == production_version
        ):
            return entry

    return None


def get_candidate_model():
    registry = _load_registry()

    for entry in registry["models"]:
        if entry["status"] == "candidate":
            return entry

    return None


def list_models():
    registry = _load_registry()
    return registry["models"]


def main():
    print(
        "===== MODEL REGISTRY ====="
    )

    production = (
        register_production_model()
    )

    print(
        "\nProduction model:"
    )

    print(
        "Version:",
        production["version"],
    )

    print(
        "Status:",
        production["status"],
    )

    print(
        "SHA256:",
        production["sha256"],
    )

    if CANDIDATE_MODEL_PATH.exists():
        candidate = (
            register_candidate_model()
        )

        print(
            "\nCandidate model:"
        )

        print(
            "Version:",
            candidate["version"],
        )

        print(
            "Status:",
            candidate["status"],
        )

        print(
            "SHA256:",
            candidate["sha256"],
        )

    print(
        "\nRegistry:",
        REGISTRY_PATH,
    )


if __name__ == "__main__":
    main()
