from datetime import datetime, timedelta, timezone
import pandas as pd
from alpaca.data.enums import DataFeed
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from .config import ALPACA_KEY, ALPACA_SECRET, BENCHMARK_SYMBOL, RAW_DATA_DIR


class AlpacaBarFetcher:
    def __init__(self, api_key: str | None = ALPACA_KEY, secret_key: str | None = ALPACA_SECRET):
        if not api_key or not secret_key:
            raise ValueError("ALPACA_KEY and ALPACA_SECRET must be set.")
        self.client = StockHistoricalDataClient(api_key, secret_key)
        RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    def fetch_bars(
        self,
        symbols: list[str],
        lookback_years: int = 10,
        batch_size: int = 15,
    ) -> dict[str, pd.DataFrame]:
        all_syms = list(dict.fromkeys([BENCHMARK_SYMBOL] + symbols))
        end_dt = datetime.now(timezone.utc) - timedelta(minutes=20)
        start_dt = end_dt - timedelta(days=int(lookback_years * 365.25))

        frames: dict[str, pd.DataFrame] = {}
        for i in range(0, len(all_syms), batch_size):
            batch = all_syms[i : i + batch_size]
            req = StockBarsRequest(
                symbol_or_symbols=batch,
                timeframe=TimeFrame.Day,
                start=start_dt,
                end=end_dt,
                feed=DataFeed.IEX,
            )
            df = self.client.get_stock_bars(req).df
            if df.empty:
                continue

            if isinstance(df.index, pd.MultiIndex):
                for sym in batch:
                    if sym in df.index.get_level_values(0):
                        sub = df.xs(sym, level=0).copy()
                        sub.index = pd.to_datetime(sub.index).tz_localize(None).normalize()
                        sub = sub[~sub.index.duplicated(keep="last")].sort_index()
                        frames[sym] = sub
            else:
                sym = batch[0]
                sub = df.copy()
                sub.index = pd.to_datetime(sub.index).tz_localize(None).normalize()
                sub = sub[~sub.index.duplicated(keep="last")].sort_index()
                frames[sym] = sub

        return frames
