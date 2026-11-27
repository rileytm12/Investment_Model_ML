# S&P 500 Low-Beta Mean-Reversion ML Data & Feature Pipeline

Dedicated repository for historical market data ingestion, stationary feature engineering, market regime labeling (`bear`, `neutral`, `bull`), and chronological `train` / `val` / `test` dataset splits.

## Repository Layout
- `src/ml_pipeline/config.py`: Universe symbols, rolling indicator windows, regime thresholds, target horizon, and split ratios.
- `src/ml_pipeline/fetcher.py`: Fetches historical daily OHLCV bars from Alpaca for target equities and `SPY`.
- `src/ml_pipeline/features.py`: Computes rolling returns, realized volatility, SMA distances, Z-scores (`20d`, `60d`), volume Z-score, rolling 90-day beta vs. `SPY`, relative strength, and rolling ADF stationarity p-values.
- `src/ml_pipeline/regime_labeler.py`: Programmatically labels trailing `SPY` regimes (`bear`, `neutral`, `bull`) and builds forward rebound targets without lookahead bias.
- `src/ml_pipeline/build_dataset.py`: Aligns features, splits chronologically (`train` / `val` / `test`), fits scalers strictly on `train`, and exports `ml_features_labeled.parquet`, `ml_splits.npz`, and `ml_metadata.json`.
- `.github/workflows/ml_pipeline.yml`: Automated weekly and on-demand (`workflow_dispatch`) dataset refresh workflow.

## Quickstart
1. Copy `.env.example` to `.env` and set `ALPACA_KEY` and `ALPACA_SECRET` (for GitHub Actions, add them under **Settings > Secrets and variables > Actions > Secrets**).
2. Install dependencies: `pip install -r requirements.txt`
3. Run the dataset pipeline: `python -m src.ml_pipeline.build_dataset`
