from datetime import datetime, timedelta, timezone
import numpy as np
import pandas as pd
from .config import (
    ALPACA_KEY,
    ALPACA_SECRET,
    BENCHMARK_SYMBOL,
    DEFAULT_SYMBOLS,
    LOOKBACK_YEARS,
)


def generate_synthetic_ohlcv(
    symbols: list[str] | None = None,
    lookback_years: int = LOOKBACK_YEARS,
) -> pd.DataFrame:
    """Deterministic fallback generator when Alpaca credentials are unavailable or return no bars."""
    syms = list(symbols or DEFAULT_SYMBOLS)
    if BENCHMARK_SYMBOL not in syms:
        syms = [BENCHMARK_SYMBOL] + syms

    rng = np.random.default_rng(42)
    n_days = max(int(lookback_years * 252), 252)
    dates = pd.bdate_range(end=datetime.now(timezone.utc).date(), periods=n_days)

    bench_rets = rng.normal(0.00035, 0.010, size=n_days)
    bench_close = 250.0 * np.cumprod(1.0 + bench_rets)

    frames = []
    for idx, sym in enumerate(syms):
        if sym == BENCHMARK_SYMBOL:
            close = bench_close
        else:
            beta = 0.45 + (idx % 8) * 0.05
            idio = rng.normal(0.0001, 0.0085, size=n_days)
            rets = beta * bench_rets + idio
            close = (60.0 + idx * 3.0) * np.cumprod(1.0 + rets)

        high = close * (1.0 + np.abs(rng.normal(0.004, 0.003, size=n_days)))
        low = close * (1.0 - np.abs(rng.normal(0.004, 0.003, size=n_days)))
        open_px = close * (1.0 + rng.normal(0.0, 0.002, size=n_days))
        volume = rng.integers(800_000, 12_000_000, size=n_days)

        frames.append(
            pd.DataFrame(
                {
                    "symbol": sym,
                    "timestamp": dates,
                    "open": open_px,
                    "high": high,
                    "low": low,
                    "close": close,
                    "volume": volume,
                }
            )
        )

    return pd.concat(frames, ignore_index=True)


class AlpacaBarFetcher:
    def __init__(
        self,
        api_key: str | None = ALPACA_KEY,
        secret_key: str | None = ALPACA_SECRET,
        lookback_years: int = LOOKBACK_YEARS,
    ) -> None:
        self.api_key = api_key
        self.secret_key = secret_key
        self.lookback_years = lookback_years

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key and self.secret_key)

    def fetch_bars(
        self,
        symbols: list[str] | None = None,
        lookback_years: int | None = None,
    ) -> pd.DataFrame:
        years = lookback_years or self.lookback_years
        syms = list(symbols or DEFAULT_SYMBOLS)
        if BENCHMARK_SYMBOL not in syms:
            syms = [BENCHMARK_SYMBOL] + syms

        if self.is_configured:
            try:
                from alpaca.data.enums import DataFeed
                from alpaca.data.historical import StockHistoricalDataClient
                from alpaca.data.requests import StockBarsRequest
                from alpaca.data.timeframe import TimeFrame

                print(
                    f"[fetcher] Using Alpaca StockHistoricalDataClient to fetch daily bars ({years}y, {len(syms)} symbols).",
                    flush=True,
                )
                client = StockHistoricalDataClient(self.api_key, self.secret_key)
                end_dt = datetime.now(timezone.utc)
                start_dt = end_dt - timedelta(days=int(years * 365.25))
                request = StockBarsRequest(
                    symbol_or_symbols=syms,
                    timeframe=TimeFrame.Day,
                    start=start_dt,
                    end=end_dt,
                    feed=DataFeed.IEX,
                )
                bars = client.get_stock_bars(request)
                df = bars.df.reset_index() if hasattr(bars, "df") and not bars.df.empty else pd.DataFrame()
                if not df.empty:
                    df["symbol"] = df["symbol"].astype(str)
                    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True).dt.tz_localize(None)
                    return df[["symbol", "timestamp", "open", "high", "low", "close", "volume"]]

                print(
                    "[fetcher] Alpaca returned empty bar data; falling back to synthetic OHLCV.",
                    flush=True,
                )
            except Exception as exc:
                print(
                    f"[fetcher] Alpaca fetch failed ({exc}); falling back to synthetic OHLCV.",
                    flush=True,
                )
        else:
            print(
                "[fetcher] Alpaca credentials not configured (ALPACA_KEY / ALPACA_SECRET missing); falling back to synthetic OHLCV.",
                flush=True,
            )

        print(
            f"[fetcher] Generating synthetic OHLCV fallback ({years}y, {len(syms)} symbols).",
            flush=True,
        )
        return generate_synthetic_ohlcv(symbols=syms, lookback_years=years)


def fetch_historical_data(
    symbols: list[str] | None = None,
    lookback_years: int | None = None,
) -> pd.DataFrame:
    fetcher = AlpacaBarFetcher(lookback_years=lookback_years or LOOKBACK_YEARS)
    return fetcher.fetch_bars(symbols=symbols, lookback_years=lookback_years)
