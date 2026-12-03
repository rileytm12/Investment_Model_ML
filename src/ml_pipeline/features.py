import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller
from .config import (
    ADF_STEP,
    ADF_WINDOW,
    BETA_WINDOW,
    SMA_LONG_WINDOW,
    SMA_MEDIUM_WINDOW,
    SMA_SHORT_WINDOW,
    VOLATILITY_WINDOW,
)


class MLFeatureBuilder:
    @staticmethod
    def rolling_beta(asset_ret: pd.Series, bench_ret: pd.Series, window: int = BETA_WINDOW) -> pd.Series:
        pair = pd.concat([asset_ret.rename("a"), bench_ret.rename("b")], axis=1)
        cov = pair["a"].rolling(window, min_periods=30).cov(pair["b"])
        var = pair["b"].rolling(window, min_periods=30).var().replace(0.0, np.nan)
        return cov / var

    @staticmethod
    def rolling_adf_pvalue(close: pd.Series, window: int = ADF_WINDOW, step: int = ADF_STEP) -> pd.Series:
        pvals = pd.Series(index=close.index, dtype=float)
        arr = close.to_numpy(dtype=float)
        for idx in range(window, len(arr), step):
            seg = arr[idx - window : idx]
            if np.isnan(seg).any() or np.std(seg) == 0.0:
                continue
            try:
                pvals.iloc[idx] = float(adfuller(seg, autolag="AIC", result_object=False)[1])
            except Exception:
                continue
        return pvals.ffill(limit=step)

    @classmethod
    def build_features(cls, symbol: str, df: pd.DataFrame, bench_df: pd.DataFrame) -> pd.DataFrame:
        out = pd.DataFrame(index=df.index)
        close = df["close"].astype(float)
        vol = df["volume"].astype(float)
        b_close = bench_df["close"].astype(float).reindex(df.index)

        out["symbol"] = symbol
        out["close"] = close
        out["return_1d"] = close.pct_change(1, fill_method=None)
        out["return_2d"] = close.pct_change(2, fill_method=None)
        out["volatility_20d"] = out["return_1d"].rolling(VOLATILITY_WINDOW).std() * np.sqrt(252)

        sma20 = close.rolling(SMA_SHORT_WINDOW).mean()
        sma60 = close.rolling(SMA_MEDIUM_WINDOW).mean()
        sma200 = close.rolling(SMA_LONG_WINDOW).mean()

        out["dist_sma_20"] = (close - sma20) / sma20
        out["dist_sma_60"] = (close - sma60) / sma60
        out["dist_sma_200"] = (close - sma200) / sma200

        std20 = close.rolling(SMA_SHORT_WINDOW).std().replace(0.0, np.nan)
        std60 = close.rolling(SMA_MEDIUM_WINDOW).std().replace(0.0, np.nan)
        out["z_score_20"] = (close - sma20) / std20
        out["z_score_60"] = (close - sma60) / std60

        vol_mean20 = vol.rolling(SMA_SHORT_WINDOW).mean()
        vol_std20 = vol.rolling(SMA_SHORT_WINDOW).std().replace(0.0, np.nan)
        out["volume_z_20"] = (vol - vol_mean20) / vol_std20

        out["beta_90d"] = cls.rolling_beta(
            out["return_1d"],
            b_close.pct_change(1, fill_method=None),
            BETA_WINDOW,
        )
        out["rel_strength_20d"] = close.pct_change(20, fill_method=None) - b_close.pct_change(
            20, fill_method=None
        )
        out["adf_pvalue_60d"] = cls.rolling_adf_pvalue(close, ADF_WINDOW, ADF_STEP)
        return out
