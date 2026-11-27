import numpy as np
import pandas as pd
from .config import (
    BEAR_DRAWDOWN_252,
    BEAR_SPREAD_200,
    BULL_MOM_60,
    BULL_SPREAD_200,
    FORWARD_DAYS,
    SMA_LONG_WINDOW,
    SMA_MEDIUM_WINDOW,
    TARGET_RETURN_THRESHOLD,
)

REGIME_MAP = {"bear": 0, "neutral": 1, "bull": 2}


class RegimeAndTargetLabeler:
    @staticmethod
    def label_regimes(bench_df: pd.DataFrame) -> pd.DataFrame:
        close = bench_df["close"].astype(float)
        out = pd.DataFrame(index=bench_df.index)

        sma200 = close.rolling(SMA_LONG_WINDOW).mean()
        out["spy_spread_200"] = (close - sma200) / sma200
        out["spy_vol_20d"] = close.pct_change(1).rolling(20).std() * np.sqrt(252)

        mom60 = close.pct_change(SMA_MEDIUM_WINDOW)
        peak252 = close.rolling(252, min_periods=60).max()
        dd252 = (close - peak252) / peak252

        is_bear = (out["spy_spread_200"] <= BEAR_SPREAD_200) & (dd252 <= BEAR_DRAWDOWN_252)
        is_bull = (out["spy_spread_200"] >= BULL_SPREAD_200) & (mom60 >= BULL_MOM_60)

        regime = np.where(is_bear, "bear", np.where(is_bull, "bull", "neutral"))
        out["market_regime"] = regime
        out["market_regime_id"] = pd.Series(regime, index=out.index).map(REGIME_MAP)
        return out

    @staticmethod
    def add_targets(
        df: pd.DataFrame,
        horizon_days: int = FORWARD_DAYS,
        threshold: float = TARGET_RETURN_THRESHOLD,
    ) -> pd.DataFrame:
        out = df.copy()
        out["forward_return"] = out["close"].shift(-horizon_days) / out["close"] - 1.0
        out["target_rebound"] = (out["forward_return"] >= threshold).astype("Int64")
        return out
