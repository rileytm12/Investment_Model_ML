# Investment_Model_ML (Unified Self-Improving Trading & ML Pipeline)

Single-repository architecture combining:
1. **Data & Regime Engineering (`src/ml_pipeline/`)**: Daily OHLCV ingestion via Alpaca (`DataFeed.IEX` with 20-minute trailing buffer), rolling statistical indicators (Z-scores, rolling beta vs. `SPY`, realized volatility, SMA distances, rolling ADF p-values), backward-looking regime classification (`bear=0`, `neutral=1`, `bull=2`), and chronological splits (`data/processed/`).
2. **Model Training & Champion/Challenger Promotion (`src/training/`)**: Trains a fast-turnover classifier targeting `1.0%–1.5%` profit within a `48-hour` holding window on low-beta S&P 500 equities, evaluates across regimes, and promotes `models/candidate/` to `models/champion/` only when risk and expectancy gates are cleared.
3. **Live Execution, Risk Guardrails & Briefings (`src/live/`)**: Intraday 30-minute execution loop using `models/champion/`, hard-coded 48h/1.0%-1.5% exits, a mandatory 7-day human-in-the-loop sell confirmation gate, and twice-daily portfolio briefings (`06:00` and `21:00`).

## Quick Start
```bash
pip install -r requirements.txt
python -m src.ml_pipeline.build_dataset
python -m src.ml_pipeline.validate_dataset
python -m src.training.train
python -m src.training.promote
python -m src.live.trading_loop
python -m src.live.briefing
```
