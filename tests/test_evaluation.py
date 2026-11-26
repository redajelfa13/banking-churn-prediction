from mlops.evaluation import compare_models


def make_metadata(
    pr_auc=0.50,
    f1=0.50,
    mcc=0.50,
):
    return {
        "test_metrics": {
            "pr_auc": pr_auc,
            "f1": f1,
            "mcc": mcc,
        }
    }


def test_candidate_improves_pr_auc():
    production = make_metadata(
        pr_auc=0.50,
        f1=0.60,
        mcc=0.40,
    )

    candidate = make_metadata(
        pr_auc=0.55,
        f1=0.50,
        mcc=0.30,
    )

    result = compare_models(
        production,
        candidate,
    )

    assert result["decision"] == "PROMOTE"
    assert result["metric"] == "pr_auc"
    assert result["candidate_value"] == 0.55
    assert result["production_value"] == 0.50


def test_candidate_loses_on_pr_auc():
    production = make_metadata(
        pr_auc=0.55,
        f1=0.50,
        mcc=0.40,
    )

    candidate = make_metadata(
        pr_auc=0.50,
        f1=0.70,
        mcc=0.60,
    )

    result = compare_models(
        production,
        candidate,
    )

    assert result["decision"] == "REJECT"
    assert result["metric"] == "pr_auc"
    assert result["candidate_value"] == 0.50
    assert result["production_value"] == 0.55


def test_equal_pr_auc_uses_f1():
    production = make_metadata(
        pr_auc=0.50,
        f1=0.50,
        mcc=0.40,
    )

    candidate = make_metadata(
        pr_auc=0.50,
        f1=0.60,
        mcc=0.30,
    )

    result = compare_models(
        production,
        candidate,
    )

    assert result["decision"] == "PROMOTE"
    assert result["metric"] == "f1"
    assert result["candidate_value"] == 0.60
    assert result["production_value"] == 0.50


def test_identical_metrics_are_rejected():
    production = make_metadata(
        pr_auc=0.50,
        f1=0.50,
        mcc=0.50,
    )

    candidate = make_metadata(
        pr_auc=0.50,
        f1=0.50,
        mcc=0.50,
    )

    result = compare_models(
        production,
        candidate,
    )

    assert result["decision"] == "REJECT"
    assert result["metric"] is None
    assert result["production_value"] is None
    assert result["candidate_value"] is None


def test_missing_production_metric_raises():
    production = make_metadata(
        pr_auc=0.50,
        f1=0.50,
        mcc=0.50,
    )

    del production["test_metrics"]["f1"]

    candidate = make_metadata(
        pr_auc=0.55,
        f1=0.55,
        mcc=0.55,
    )

    import pytest

    with pytest.raises(
        KeyError,
        match="Production metadata missing metric: f1",
    ):
        compare_models(
            production,
            candidate,
        )


def test_missing_candidate_metric_raises():
    production = make_metadata(
        pr_auc=0.50,
        f1=0.50,
        mcc=0.50,
    )

    candidate = make_metadata(
        pr_auc=0.55,
        f1=0.55,
        mcc=0.55,
    )

    del candidate["test_metrics"]["mcc"]

    import pytest

    with pytest.raises(
        KeyError,
        match="Candidate metadata missing metric: mcc",
    ):
        compare_models(
            production,
            candidate,
        )
