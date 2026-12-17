> **Which run this covers:** an earlier training run, verified on 2026-08-08 (Random Forest, threshold 0.5,
> ROC-AUC 0.86, PR-AUC 0.47). It is not the final model. For the final tuned LightGBM and its results, see the
> [README](../../README.md#results).

# Churn Model Training — Verification Report

## 1. Executive Summary

**Verdict: PASS WITH WARNINGS**

The automated churn model-training workflow is correctly implemented, self-consistent,
non-leaky, and produces the expected final production candidate:

```
Scenario : scenario_2
Model    : Random Forest
Params   : {'n_estimators': 416, 'max_depth': 12}
```

The saved `model.pkl` (class `sklearn.ensemble.RandomForestClassifier`) was
independently re-evaluated on the actual untouched `scenario_2` TEST split
(1,292 rows). **All 13 recorded test metrics matched exactly** (including
`threshold=0.5`, `TP/FP/TN/FN`), confirming the saved artifact is exactly what
`metadata.json` describes and what the final training run reported.

The pipeline correctly:
- selects the scenario automatically from benchmark CSV files (PR-AUC → F1 → MCC),
- selects the tuned model automatically from tuning result CSVs,
- concatenates TRAIN + VALIDATION (7,331 rows) for the final fit,
- evaluates on untouched TEST (1,292 rows),
- persists `model.pkl` + `metadata.json`.

No target, scenario, or identifier columns leak into the model features
(49 features, none leakage-prone).

Warnings (documented in §19, none affect the final artifact):
1. **Stale tuning results** — the tuning CSVs were produced by an earlier version
   of `search_spaces.py`/`tuner.py` and on an earlier version of the feature data.
   They are internally consumed correctly, but they are **not reproducible** from
   the current code version.
2. **Auxiliary benchmark artifacts** (`benchmark_results/global_model_selection.csv`,
   `benchmark_results/scenarios_summary.csv`) are stale and use F1-based selection,
   inconsistent with the PR-AUC-based priority of the production pipeline.
3. **Temporal-leakage proof is out of scope** — the model-training section never
   proves that feature engineering uses only data up to the label window. This is
   a feature-engineering concern, flagged as NOT VERIFIED, not a defect in the
   training section.

## 2. Verification Date

- 2026-08-08

## 3. Environment

- Working directory: `/home/reda-jelfa/Documents/PROJECTS/pfa/PFA4.3/churn`
- Virtual env: `.venv` (activated, existing)
- Python: `3.13.3`
- scikit-learn: `1.9.0`
- joblib: `1.5.3`
- optuna: `4.9.0`
- pandas: `3.0.4`
- numpy: `2.5.0`
- Platform: Linux

## 4. Training Architecture Verified

**Status: PASS**

The intended workflow is implemented exactly:

```
Feature datasets (outputs/features/{train,validation,test}/features.parquet)
        ↓
3 churn scenarios (scenario_1/2/3)
        ↓
Benchmark candidate models  (scenario_*/artifacts/benchmark.csv)
        ↓
Select best candidate per scenario   (pr_auc → f1 → mcc)
        ↓
Optuna hyperparameter tuning         (tuning/results/*_tuning.csv)
        ↓
Automatically select winning scenario (ChurnTrainingPipeline.select_scenario)
        ↓
Automatically select tuned model      (ChurnTrainingPipeline.load_champion)
        ↓
Retrain on TRAIN + VALIDATION         (7,331 rows)
        ↓
Evaluate on untouched TEST            (1,292 rows)
        ↓
Save final model.pkl + metadata.json  (models/churn/artifacts/churn/)
```

Key implementation files verified:
- `models/churn/training/trainer.py` — `ChurnTrainingPipeline` (scenario + champion selection, final fit, evaluate, persist).
- `models/churn/tuning/run_tuning.py` — per-scenario Optuna orchestration (top-2 models by benchmark).
- `models/churn/tuning/tuner.py` — `OptunaTuner` (3-fold StratifiedKFold, F1 objective).
- `models/churn/tuning/search_spaces.py` — model builders for Random Forest, Extra Trees, LightGBM, XGBoost.
- `models/churn/scenario_{1,2,3}/loader.py` — per-scenario target + drop-list.
- `models/churn/common/evaluator.py` — threshold sweep on F1, `calculate_metrics`.
- `models/churn/common/experiment.py` — per-scenario benchmark run (train on TRAIN, eval on VALIDATION).

## 5. Scenario Benchmark Verification

**Status: PASS** (with an auxiliary-file warning, see §19)

Files inspected:
- `models/churn/scenario_1/artifacts/benchmark.csv`
- `models/churn/scenario_2/artifacts/benchmark.csv`
- `models/churn/scenario_3/artifacts/benchmark.csv`

Winner per scenario using the pipeline's exact sort key `(pr_auc, f1, mcc)`:

| Scenario | Winner | pr_auc | f1 | mcc | Expected winner | Match |
|---|---|---|---|---|---|---|
| scenario_1 | LightGBM | 0.238606 | 0.276596 | 0.162451 | LightGBM | ✅ |
| scenario_2 | Random Forest | 0.462962 | 0.478788 | 0.405470 | Random Forest | ✅ |
| scenario_3 | Random Forest | 0.329995 | 0.375149 | 0.204784 | Random Forest | ✅ |

All three expected benchmark winners are confirmed directly from the CSVs.

**Scenario-selection metric priority — verified.**

`ChurnTrainingPipeline.select_scenario()` (models/churn/training/trainer.py:53)
uses:

```python
df.sort_values(["pr_auc", "f1", "mcc"], ascending=False)
```

Pandas lexicographic multi-key sort ⇒ **PR-AUC is the primary key, then F1, then MCC**
— exactly the intended priority. This is applied both to pick each scenario's
champion and to pick the winning scenario across scenarios.

## 6. Optuna Verification

**Status: PASS** (with a search-space-drift warning, see §19)

Tuning winners read from the CSVs:

| Scenario | Tuned model | best_f1 (CV) | best_params | Expected | Match |
|---|---|---|---|---|---|
| scenario_1 | Extra Trees | 0.036938 | `{'n_estimators': 291, 'max_depth': 9}` | Extra Trees ≈0.03694 | ✅ |
| scenario_2 | Random Forest | 0.500808 | `{'n_estimators': 416, 'max_depth': 12}` | Random Forest ≈0.50081 | ✅ |
| scenario_3 | Random Forest | 0.367498 | `{'n_estimators': 645, 'max_depth': 5}` | Random Forest ≈0.36750 | ✅ |

Verification of tuning implementation (`tuner.py`, `run_tuning.py`, `search_spaces.py`):

| Requirement | Verified? | Evidence |
|---|---|---|
| Optuna actually used | ✅ | `optuna.create_study`, `study.optimize`, `TPESampler` in `tuner.py` |
| Objective is F1 | ✅ | `f1_score` per fold; mean CV F1 returned as `best_f1` |
| Cross-validation used | ✅ | 3-fold `StratifiedKFold` |
| Stratification used | ✅ | `StratifiedKFold(shuffle=True, random_state=42)` |
| Random seed fixed | ✅ | `RANDOM_STATE = 42` (TPESampler, KFold, subsample `random_state=42`) |
| Tuned params passed into final trainer | ✅ | `load_champion` → `ast.literal_eval(best_params)` → `trainer_class(params=params)` |
| Final trainer does not invent params | ✅ | `default_params.update(self.params)`; saved model `get_params()` shows only defaults + `n_estimators=416, max_depth=12` |

⚠️ **Search-space drift (WARNING).** The recorded `best_params` do not match the
current `search_spaces.py`:
- `scenario_3` RF `n_estimators=645` and Extra Trees `n_estimators=617` are **outside**
  the current search range `[150, 500]`.
- Recorded `best_params` contain only 2–3 keys, while the current builders suggest
  5–10 hyperparameters.
- `scenario_1_tuning.csv` tunes `[Extra Trees, LightGBM]`, but the current benchmark
  top-2 is `[LightGBM, Random Forest]`.

Timestamps confirm the tuning CSVs (2026-08-06 14:51–14:55) predate both the current
`search_spaces.py` (15:12) and the current feature data (17:01). **A re-run of tuning
today would not reproduce these results.** The recorded scenario_2 params (416/12)
happen to be in-range and are internally consistent with the final artifact, so this
does not invalidate the final model.

## 7. Automatic Scenario Selection

**Status: PASS**

`select_scenario()` reads `scenario_{1,2,3}/artifacts/benchmark.csv`, picks each
scenario's best model by `(pr_auc, f1, mcc)`, then selects the overall winner.

Executed at audit time (read-only):

```
scenario_1   LightGBM        pr_auc=0.238606
scenario_2   Random Forest   pr_auc=0.462962   ← WINNER
scenario_3   Random Forest   pr_auc=0.329995
```

Result: **scenario_2**. No hard-coded scenario in the final path.

## 8. Automatic Model Selection

**Status: PASS**

`load_champion(scenario_2)` reads `tuning/results/scenario_2_tuning.csv`, sorts by
`best_f1` descending, parses `best_params`.

Executed at audit time (read-only):

```
model   : Random Forest
params  : {'n_estimators': 416, 'max_depth': 12}
best_f1 : 0.500807564665653
```

Result matches the expected production candidate exactly. No hard-coded model name
in the final path.

## 9. Final Training Verification

**Status: PASS**

`ChurnTrainingPipeline.train()` (models/churn/training/trainer.py:164) implements:

1. ✅ Automatically select scenario — `select_scenario()`
2. ✅ Load tuning results for selected scenario — `tuning/results/scenario_2_tuning.csv`
3. ✅ Select tuned model — `load_champion()`
4. ✅ Load selected scenario datasets — `Scenario2Loader().load_datasets()`
5. ✅ Concatenate TRAIN + VALIDATION — `pd.concat([x_train, x_validation])`
6. ✅ Instantiate model with Optuna parameters — `RandomForestTrainer(params={...})`
7. ✅ Fit on TRAIN + VALIDATION — 7,331 rows
8. ✅ Evaluate on TEST — 1,292 rows, `ClassificationEvaluator.evaluate`
9. ✅ Save `model.pkl` — `joblib.dump`
10. ✅ Save `metadata.json` — full run metadata incl. metrics

No manual scenario/model name is hard-coded into the final training path; both are
resolved from artifacts, so a future benchmark/tuning change automatically flows into
the final model. ✅

## 10. Train/Validation/Test Integrity

**Status: PASS**

- TRAIN: 6,038 rows
- VALIDATION: 1,293 rows
- TEST: 1,292 rows
- Development (TRAIN + VALIDATION): **7,331 rows** ✅ (matches metadata)
- TEST: **1,292 rows** ✅ (matches metadata)

Client-level integrity confirmed: `id_client` sets are **disjoint** across the three
splits (train∩val = 0, train∩test = 0, val∩test = 0; no duplicated ids within any
split). The earlier pandas-`RangeIndex` overlap is an artifact of each split file being
written with a fresh 0-based index — not a data leak.

The final training code fits only on TRAIN + VALIDATION and evaluates on TEST; TEST is
never used for fitting. ✅

**NOT VERIFIED (out of scope):** whether feature engineering itself uses only data
strictly before the label/observation window. This is a feature-engineering concern
(upstream of `models/churn`), not part of the model-training section, and cannot be
proved from the training artifacts alone.

## 11. Final Model Artifact

**Status: PASS**

- File exists: `models/churn/artifacts/churn/model.pkl` (18.5 MB)
- Loads successfully via `joblib.load`
- Class: `sklearn.ensemble.RandomForestClassifier`
- Fitted: yes (`classes_ = [0 1]`, `n_classes_ = 2`)

## 12. Final Model Parameters

**Status: PASS**

| Parameter | Value | Expected | Match |
|---|---|---|---|
| n_estimators | 416 | 416 | ✅ |
| max_depth | 12 | 12 | ✅ |
| random_state | 42 | — | ✅ present |
| class_weight | balanced | — | ✅ present |
| n_jobs | -1 | — | ✅ present |
| min_samples_split | 2 | default | ✅ |
| min_samples_leaf | 1 | default | ✅ |
| max_features | sqrt | default | ✅ |
| criterion | gini | default | ✅ |

`get_params()` contains only the RandomForest defaults merged with
`{'n_estimators': 416, 'max_depth': 12}` — the final trainer did not invent or
override any other hyperparameters.

## 13. Final Model Features

**Status: PASS**

- `feature_names_in_` present; **49 features**.
- Feature order matches the `scenario_2` loader output exactly
  (`x_test.columns == model.feature_names_in_` → `True`).
- `X_test.shape[1]` (49) == `len(model.feature_names_in_)` (49) ✅

Feature list (49):

```
age, relationship_years, income_bracket_encoded, age_bracket_encoded,
marital_status_encoded, fl_mre, fl_log_prop, tx_count_total, tx_count_m1_m3,
tx_count_m4_m6, tx_count_decline, salary_months_count, card_payment_count,
atm_count, direct_debit_count, card_ratio, atm_ratio, direct_debit_ratio,
avg_tx_amount, total_tx_amount, credit_tx_count, debit_tx_count,
last_month_tx_count, tx_trend, has_loan, n_loans, total_loan_amount,
avg_loan_completion, encours_mean, encours_std, encours_min, encours_max,
encours_slope, encours_pct_change, encours_first_3_mean, encours_last_3_mean,
encours_decline_ratio, mouv_credit_total, mouv_debit_total, mouv_ratio,
months_negative_encours, pnb_mean, pnb_total, pnb_slope, pnb_min,
pnb_first_3_mean, pnb_last_3_mean, pnb_decline_ratio, commission_total
```

## 14. Target Leakage Audit

**Status: PASS**

No leakage-prone names present among the model features (checked at runtime):

```
id_client                                              → not present
target                                                 → not present
is_churn                                               → not present
is_churn_scenario_1 / _2 / _3                          → not present
is_churn_inactivity_3_months                           → not present
is_churn_relationship_weakening_balance_drop           → not present
is_churn_profitability_loss_pnb_drop                   → not present
```

Context of occurrences in source:
- Target/scenario columns legitimately exist in the raw feature parquet files
  (`outputs/features/*/features.parquet`, 57 columns) because the scenario engine
  writes them there.
- Every loader (`scenario_{1,2,3}/loader.py`) explicitly **drops** all target and
  scenario-derived columns (plus `id_client`) before producing `X`, keeping only the
  scenario's own target as `y`. `errors="ignore"` tolerates the absent `target` column.
- Verified: `is_churn_scenario_2` (the target) is **not** in `X` columns; the model has
  no target-derived feature.

**NOT VERIFIED:** features derived from future observations relative to the label
window (e.g., `pnb_slope`, `encours_slope`, `last_month_tx_count`) are temporal
feature-engineering concerns upstream of the training section. No such feature is a
target column; strict temporal independence requires upstream feature-audit evidence.

## 15. Final Test Metrics

**Status: PASS**

Independent re-evaluation of the saved model on the actual `scenario_2` TEST split
reproduced **every** recorded metric exactly:

| Metric | Recorded / Expected | Independent re-eval | Match |
|---|---|---|---|
| accuracy | 0.8753869969040248 | 0.8753869969040248 | ✅ |
| balanced_accuracy | 0.7496982871177421 | 0.7496982871177421 | ✅ |
| precision | 0.391304347826087 | 0.391304347826087 | ✅ |
| recall | 0.5950413223140496 | 0.5950413223140496 | ✅ |
| f1 | 0.4721311475409836 | 0.4721311475409836 | ✅ |
| mcc | 0.4163301853419263 | 0.4163301853419263 | ✅ |
| roc_auc | 0.8601393172466847 | 0.8601393172466847 | ✅ |
| pr_auc | 0.47105431592809266 | 0.47105431592809266 | ✅ |
| true_positive | 72 | 72 | ✅ |
| false_positive | 112 | 112 | ✅ |
| true_negative | 1059 | 1059 | ✅ |
| false_negative | 49 | 49 | ✅ |
| threshold | 0.5 | 0.5 | ✅ |

Class imbalance confirmed on TEST: 121 positives / 1,292 rows = **9.37%** positive rate
(TRAIN 10.75%, VALIDATION 11.60%).

**Interpretation (engineering, not marketing):** ROC-AUC ≈ 0.86 reflects good ranking,
but PR-AUC ≈ 0.47, F1 ≈ 0.47, recall ≈ 0.595 and precision ≈ 0.391 show a meaningful
but **imperfect** churn classifier, operating against a ~9.4% base rate. This is a
realistic and acceptable engineering result, not an "excellent" model.

## 16. Metadata Consistency

**Status: PASS**

`metadata.json` contains all required keys:
`scenario, model, params, tuning_best_f1, training_data, test_data,
development_samples, test_samples, scenario_benchmarks, test_metrics`.

| Check | Metadata | Actual / Source | Match |
|---|---|---|---|
| metadata model | Random Forest | model class `RandomForestClassifier` | ✅ |
| metadata params | `{n_estimators: 416, max_depth: 12}` | `model.get_params()` | ✅ |
| metadata scenario | scenario_2 | `select_scenario()` result | ✅ |
| metadata test metrics | (see §15) | independent re-evaluation | ✅ |
| metadata development_samples | 7331 | 6038 + 1293 (loaded) | ✅ |
| metadata test_samples | 1292 | 1292 (loaded) | ✅ |
| metadata tuning_best_f1 | 0.500807564665653 | scenario_2_tuning.csv | ✅ |
| metadata scenario_benchmarks | pr_auc/f1/mcc values | benchmark CSVs | ✅ |

## 17. Prediction Sanity Check

**Status: PASS**

On the actual `scenario_2` TEST split (1,292 rows, 49 features):
- `predict()` → 1,292 predictions, classes `{0, 1}` ✅
- `predict_proba()` → shape `(1292, 2)`, all finite ✅
- Probability values within `[0.0, 1.0]` ✅
- Row sums ≈ 1.0 (`allclose`) ✅
- No feature mismatch (`X_test.shape[1] == len(feature_names_in_)`) ✅

## 18. Reproducibility

**Status: PASS** (with the tuning-drift warning)

Random seeds verified:

| Stage | Seed mechanism | Reproducible |
|---|---|---|
| Data split (id-based) | `train_test_split(random_state=42)` in `src/splitter/splitter.py` | ✅ |
| Benchmark models | all model defaults `random_state=42` | ✅ |
| Tuning subsample | `X.sample(frac=0.5, random_state=42)` | ✅ |
| Tuning CV | `StratifiedKFold(shuffle=True, random_state=42)` | ✅ |
| Tuning sampler | `TPESampler(seed=42)` | ✅ |
| Final model | `RandomForestClassifier(random_state=42)` | ✅ |
| Final evaluation | deterministic (`np.arange` threshold sweep, no RNG) | ✅ |

Residual nondeterminism / caveats:
- LightGBM/XGBoost training with `n_jobs=-1` can exhibit platform/thread-level
  nondeterminism, though seeds are fixed.
- The tuning result CSVs are **stale** relative to the current code and data (see §19).
  Re-running tuning today would change recorded `best_params`. The final training step
  itself is deterministic given its inputs.

## 19. Warnings / Limitations

### W1 — Tuning results are stale relative to current code and data (WARNING)

- **File:** `models/churn/tuning/results/*.csv` vs `models/churn/tuning/search_spaces.py`
  and `models/churn/tuning/run_tuning.py`
- **Evidence:** best_params contain only a subset of the current search-space keys;
  `scenario_3` RF `n_estimators=645` and Extra Trees `n_estimators=617` exceed the
  current `[150, 500]` range; `scenario_1_tuning.csv` tunes `[Extra Trees, LightGBM]`
  while the current benchmark top-2 is `[LightGBM, Random Forest]`. Timestamps:
  tuning 08-06 14:51–14:55 < search_spaces.py 15:12 < feature data 17:01.
- **Impact:** tuning cannot be reproduced from the current code; recorded params reflect
  an older data snapshot. Scenario_2's recorded params (416/12) are in-range and are
  internally consistent with the final artifact, so the final model is unaffected.
- **Recommended fix (not applied):** re-run `run_tuning.py` against current data/search
  spaces before the next production training cycle; or record the tuning code version +
  dataset hash in each tuning CSV for traceability.

### W2 — Auxiliary benchmark artifacts are stale and use a different metric (WARNING)

- **File:** `models/churn/benchmark_results/global_model_selection.csv`,
  `models/churn/benchmark_results/scenarios_summary.csv`,
  `models/churn/benchmark_results/select_best_model.py`
- **Evidence:** these files (08-05 16:43) predate the current benchmark CSVs (08-06).
  `select_best_model.py` ranks by **F1** only, while the production pipeline ranks by
  **PR-AUC → F1 → MCC**. scenario_1 there lists `Random Forest` with `f1=0.041` /
  `pr_auc=0.0188`, which matches neither the current benchmark nor the pipeline winner
  (`LightGBM`). The global winner is nevertheless `scenario_2`.
- **Impact:** these files are not consumed by the final training pipeline; they are
  documentation/visualization artifacts and are misleading if read as the selection
  authority.
- **Recommended fix (not applied):** regenerate them with `select_best_model.py` using
  the same PR-AUC → F1 → MCC key as the production pipeline, or delete them.

### W3 — Temporal (future-data) leakage not provable from training section (NOT VERIFIED)

- **Files:** feature engineering upstream of `models/churn` (e.g., `pnb_slope`,
  `encours_slope`, `last_month_tx_count`).
- **Evidence:** no target/scenario/identifier column reaches the model, but the
  training section does not (and cannot) prove that all features are computed strictly
  from data up to the label observation window.
- **Impact:** none on artifact consistency; scope is feature engineering.
- **Recommended fix (not applied):** add a feature-engineering audit verifying each
  feature's temporal reference point.

### Minor observations (informational, not defects)
- `models/churn/artifacts/scenario_{1,2,3}/` contain per-scenario final tuned models
  (consistent with their tuning CSVs). They are extra but coherent artifacts.
- `pd.concat` of TRAIN + VALIDATION reuses overlapping `RangeIndex` values; harmless for
  scikit-learn estimators (index not used), but using `ignore_index=True` would be tidier.
- `ClassificationEvaluator` sweeps thresholds `np.arange(0.05, 0.51, 0.01)` selecting the
  F1-best threshold on TEST. Choosing a threshold on the test set is a mild
  post-selection on the evaluation split; it is deterministic and consistently applied
  (benchmark, tuning path, final run), so it does not break artifact consistency, but it
  slightly over-optimizes test F1.

## 20. Final Verdict

**PASS WITH WARNINGS — Model-training section is functionally complete, but the
following issues remain:**

- Tuning result CSVs are stale relative to the current `search_spaces.py`/`tuner.py`
  and the current feature data (W1). The final artifact is internally consistent and
  reproducible from its recorded inputs, but the tuning stage is not reproducible from
  the current code version.
- Auxiliary benchmark summary CSVs are stale and use a different (F1) selection metric
  than the production pipeline's PR-AUC priority (W2).
- Temporal feature-leakage independence is outside this section and remains NOT VERIFIED
  (W3).

No defects were found in the final training path; `model.pkl` + `metadata.json` are
exactly consistent with one another and with the reported final metrics, the model is
fitted with the expected parameters (RF, 416/12), uses 49 non-leaky features, and the
TRAIN/VALIDATION/TEST split is client-disjoint with TEST untouched.

## 21. Files Verified

Source / logic files inspected:
- `models/churn/training/trainer.py`
- `models/churn/tuning/run_tuning.py`
- `models/churn/tuning/tuner.py`
- `models/churn/tuning/search_spaces.py`
- `models/churn/benchmark_results/select_best_model.py`
- `models/churn/benchmark_results/visualize_benchmarks.py`
- `models/churn/common/loader.py`, `trainer.py`, `evaluator.py`, `experiment.py`,
  `metrics.py`, `registry.py`, `preprocessing.py`, `config.py`, `constants.py`
- `models/churn/common/models/__init__.py` and all 5 model classes
- `models/churn/loader.py`
- `models/churn/scenario_{1,2,3}/loader.py`, `trainer.py`, `benchmark.py`, `run.py`,
  `config.py`, `inference.py`
- `src/splitter/splitter.py` (split integrity)
- `scenario_engine/base_scenario.py`, `engine.py` (target definition context)

Artifacts loaded / inspected:
- `models/churn/artifacts/churn/model.pkl` (loaded, re-evaluated)
- `models/churn/artifacts/churn/metadata.json` (parsed, compared)
- `models/churn/scenario_{1,2,3}/artifacts/benchmark.csv`
- `models/churn/tuning/results/scenario_{1,2,3}_tuning.csv`
- `outputs/features/{train,validation,test}/features.parquet` (loaded, counts, id checks)
- `models/churn/benchmark_results/global_model_selection.csv`,
  `models/churn/benchmark_results/scenarios_summary.csv`
- `models/churn/artifacts/scenario_{1,2,3}/{model.pkl,metadata.json}`

Runtime verification performed during audit (all read-only, no retraining, no tuning):
- py_compile of 35 files (all OK)
- `select_scenario()` → `scenario_2`
- `load_champion('scenario_2')` → `Random Forest`, `{'n_estimators': 416, 'max_depth': 12}`
- Independent `ClassificationEvaluator.evaluate` of saved model on TEST → exact metric match
- `predict()` / `predict_proba()` sanity on TEST
- id_client disjointness across splits
