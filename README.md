# Banking churn prediction

Churn prediction pipeline for retail banking, built during my PFA internship at Saham Bank. All data here is synthetic and produced by the included simulator; no real customer data is published.

The pipeline goes from a simulated year of bank activity to a scored customer list: ingestion and quality checks, cleaning and business rules, three churn label definitions, feature engineering, model benchmarking with Optuna tuning, SHAP explanations, batch inference, and a small MLOps layer (registry, promotion, rollback, PSI drift). Results are browsable in a PySide6 desktop app.

## Churn definitions

1. Inactivity: the customer stops transacting
2. Relationship weakening: balances and account movements decline
3. Profitability loss: net banking income (PNB) deteriorates

Each is benchmarked with logistic regression, random forest, extra trees, XGBoost and LightGBM. The production scenario is picked by PR-AUC, then F1, then MCC.

## Results

Scenario 2 with a tuned LightGBM, on a held-out test set of 3,934 customers:

| ROC-AUC | PR-AUC | F1 | Precision | Recall | MCC |
|---|---|---|---|---|---|
| 0.870 | 0.585 | 0.562 | 0.605 | 0.524 | 0.515 |

Threshold 0.31, chosen by an F1 sweep. The strongest signals are declining balances (`encours_decline_ratio`, `encours_slope`) and the movement ratio (`mouv_ratio`).

<p align="center">
  <img src="docs/images/shap_importance.png" width="48%">
  <img src="docs/images/shap_summary.png" width="48%">
</p>

## Layout

```
simulator/        synthetic bank data generator
src/              ingestion, quality, splitting, cleaning, business rules, features
scenario_engine/  the three churn labels
models/churn/     benchmarking, tuning, training
explainability/   SHAP analysis
inference/        batch scoring
mlops/            registry, promotion, rollback, drift
dashboard/        PySide6 app
tests/
```

## Run

Python 3.13.

```bash
pip install -r requirements.txt
python run_pipeline.py        # simulate, train, explain, score, open the dashboard
python -m pytest tests/ -q
```

Stages can also be run alone, e.g. `python -m simulator.run` or `python -m models.churn.run`. The simulator writes several GB to `data/` and `outputs/` (git-ignored). `.env` is only needed for the optional PostgreSQL loader.
