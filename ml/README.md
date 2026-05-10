# ML Pipeline (stubbed)

> **Status:** placeholder. The real training + inference pipeline is **not**
> implemented yet. Predictions are currently served by a hardcoded mock in
> [`backend/app/ml_client/predictor.py`](../backend/app/ml_client/predictor.py).

When we're ready to build the real pipeline, this folder will hold:

- `nba_ml/data/` — ingest raw data (NBA API, box scores)
- `nba_ml/features/` — feature engineering (rolling stats, matchups)
- `nba_ml/models/` — model definitions (XGBoost, sklearn)
- `nba_ml/training/` — CLI entrypoints for training + evaluation
- `nba_ml/inference/` — loaded by the backend to serve predictions
- `nba_ml/pipelines/` — orchestration (daily ingest, nightly retrain)
- `artifacts/` — serialized model bundles

Until then, the backend's `MockPredictor` produces deterministic, plausible
outputs so the rest of the app can be built end-to-end.
