# S&P 500 Low-Beta Mean-Reversion ML Pipeline

Dedicated repository for machine learning feature engineering, regime labeling (`bull`, `neutral`, `bear`), chronological train/validation/test dataset construction, and baseline model training—separate from the live trading agent and model-serving/training repos.

## Structure
- `src/ml_pipeline/config.py`: Feature windows, regime thresholds, target horizon, and split ratios.
- `src/ml_pipeline/fetcher.py`: Fetches historical daily OHLCV bars from Alpaca for target equities and `SPY`.
- `src/ml_pipeline/features.py`: Computes stationary & relative features (Z-scores, rolling 90d beta, realized volatility, SMA distances, rolling ADF p-values).
- `src/ml_pipeline/regime_labeler.py`: Classifies trailing benchmark regimes (`bear`, `neutral`, `bull`) and builds forward return / target labels without lookahead bias.
- `src/ml_pipeline/build_dataset.py`: Aligns features, splits chronologically (`train` / `val` / `test`), fits scalers strictly on `train`, and exports ML-ready datasets (`parquet`, `npz`, `json`).
- `src/ml_pipeline/train_baseline.py`: Runs time-series cross-validation and evaluates a baseline classifier across market regimes.

## Quickstart
1. Copy `.env.example` to `.env` and fill in `ALPACA_KEY` and `ALPACA_SECRET`.
2. Install requirements: `pip install -r requirements.txt`
3. Build ML dataset & splits: `python -m src.ml_pipeline.build_dataset`
4. Run baseline ML check: `python -m src.ml_pipeline.train_baseline`
