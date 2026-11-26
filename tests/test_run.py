from mlops import run


def test_pipeline_skips_promotion_when_drift_detected(
    monkeypatch,
):
    calls = []

    def fake_monitoring():
        calls.append("monitoring")

    def fake_drift():
        calls.append("drift")
        return {
            "drift_detected": True,
        }

    def fake_promotion():
        calls.append("promotion")
        return {
            "decision": "PROMOTE",
        }

    monkeypatch.setattr(
        run,
        "monitoring_pipeline",
        fake_monitoring,
    )

    monkeypatch.setattr(
        run,
        "drift_pipeline",
        fake_drift,
    )

    monkeypatch.setattr(
        run,
        "promotion_pipeline",
        fake_promotion,
    )

    result = run.main()

    assert calls == [
        "monitoring",
        "drift",
    ]

    assert result["monitoring"] == "completed"
    assert result["drift"]["drift_detected"] is True
    assert result["promotion"] == "skipped"


def test_pipeline_runs_promotion_when_no_drift(
    monkeypatch,
):
    calls = []

    def fake_monitoring():
        calls.append("monitoring")

    def fake_drift():
        calls.append("drift")
        return {
            "drift_detected": False,
        }

    def fake_promotion():
        calls.append("promotion")
        return {
            "decision": "PROMOTE",
            "version": "v2",
        }

    monkeypatch.setattr(
        run,
        "monitoring_pipeline",
        fake_monitoring,
    )

    monkeypatch.setattr(
        run,
        "drift_pipeline",
        fake_drift,
    )

    monkeypatch.setattr(
        run,
        "promotion_pipeline",
        fake_promotion,
    )

    result = run.main()

    assert calls == [
        "monitoring",
        "drift",
        "promotion",
    ]

    assert result["monitoring"] == "completed"
    assert result["drift"]["drift_detected"] is False
    assert result["promotion"]["decision"] == "PROMOTE"
    assert result["promotion"]["version"] == "v2"
