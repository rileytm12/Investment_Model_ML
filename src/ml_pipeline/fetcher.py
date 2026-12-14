import os
import numpy as np
import pandas as pd
from src.ml_pipeline.config import PIPELINE_CFG
from src.shared.alpaca_client import AlpacaBridge


def generate_synthetic_ohlcv(symbols: list[str], lookback_years: int = 10) -> pd.DataFrame:
    """Deterministic fallback generator if Alpaca credentials are absent during local offline tests."""
    rng = np.random.default_rng(42)
    n_days = int(lookback_years * 252)
    dates = pd.bdate_range(end=pd.Timestamp.now(tz="UTC").normalize(), periods=n_days)

    spy_rets = rng.normal(0.00035, 0.010, size=n_days)
    spy_close = 250.0 * np.cumprod(1.0 + spy_rets)

    frames = []
    for idx, sym in enumerate(symbols):
        if sym == "SPY":
            close = spy_close
        else:
            beta = 0.45 + (idx % 8) * 0.05  # Low-beta range ~0.45 - 0.80
            idio = rng.normal(0.0001, 0.0085, size=n_days)
            rets = beta * spy_rets + idio
            close = (60.0 + idx * 3.0) * np.cumprod(1.0 + rets)

        high = close * (1.0 + np.abs(rng.normal(0.004, 0.003, size=n_days)))
        low = close * (1.0 - np.abs(rng.normal(0.004, 0.003, size=n_days)))
        open_px = close * (1.0 + rng.normal(0.0, 0.002, size=n_days))
        volume = rng.integers(800_000, 12_000_000, size=n_days)

        frames.append(pd.DataFrame({
            "symbol": sym,
            "timestamp": dates,
            "open": open_px,
            "high": high,
            "low": low,
            "close": close,
            "volume": volume,
        }))

    return pd.concat(frames, ignore_index=True)


def fetch_historical_data(lookback_years: int | None = None) -> pd.DataFrame:
    years = lookback_years or int(os.getenv("LOOKBACK_YEARS", PIPELINE_CFG.default_lookback_years))
    bridge = AlpacaBridge()
    if bridge.is_configured:
        print(
            f"[fetcher] Using AlpacaBridge to fetch daily bars ({years}y, {len(PIPELINE_CFG.universe_symbols)} symbols).",
            flush=True,
        )
        df = bridge.fetch_daily_bars(PIPELINE_CFG.universe_symbols, lookback_years=years)
        if not df.empty:
            return df
        print(
            "[fetcher] AlpacaBridge returned empty data; falling back to synthetic OHLCV.",
            flush=True,
        )
    else:
        print(
            "[fetcher] AlpacaBridge not configured; falling back to synthetic OHLCV.",
            flush=True,
        )

    print(
        f"[fetcher] Generating synthetic OHLCV fallback ({years}y, {len(PIPELINE_CFG.universe_symbols)} symbols).",
        flush=True,
    )
    return generate_synthetic_ohlcv(PIPELINE_CFG.universe_symbols, lookback_years=years)


class AlpacaBarFetcher:
    """Compatibility wrapper around AlpacaBridge / synthetic OHLCV fallback."""

    def fetch_bars(self, symbols: list[str], lookback_years: int | None = None) -> dict[str, pd.DataFrame]:
        years = lookback_years or int(os.getenv("LOOKBACK_YEARS", PIPELINE_CFG.default_lookback_years))
        fetch_symbols = list(dict.fromkeys([*symbols, "SPY"]))
        bridge = AlpacaBridge()
        df: pd.DataFrame | None = None
        if bridge.is_configured:
            fetched = bridge.fetch_daily_bars(fetch_symbols, lookback_years=years)
            if not fetched.empty:
                df = fetched
        if df is None or df.empty:
            df = generate_synthetic_ohlcv(fetch_symbols, lookback_years=years)

        frames: dict[str, pd.DataFrame] = {}
        for sym, grp in df.groupby("symbol"):
            sym_df = grp.drop(columns=["symbol"]).copy()
            if "timestamp" in sym_df.columns:
                sym_df["timestamp"] = pd.to_datetime(sym_df["timestamp"])
                sym_df = sym_df.set_index("timestamp")
            frames[str(sym)] = sym_df.sort_index()
        return frames
