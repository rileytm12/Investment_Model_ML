import json
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from .config import (
    BENCHMARK_SYMBOL,
    DEFAULT_SYMBOLS,
    FEATURE_COLUMNS,
    LOOKBACK_YEARS,
    PROCESSED_DATA_DIR,
    TARGET_COLUMN,
    TEST_RATIO,
    TRAIN_RATIO,
    VAL_RATIO,
)
from .features import MLFeatureBuilder
from .fetcher import AlpacaBarFetcher
from .regime_labeler import RegimeAndTargetLabeler


def split_chronologically(df: pd.DataFrame) -> pd.DataFrame:
    dates = sorted(df.index.unique())
    n = len(dates)
    train_cut = dates[max(int(n * TRAIN_RATIO) - 1, 0)]
    val_cut = dates[max(int(n * (TRAIN_RATIO + VAL_RATIO)) - 1, 0)]

    out = df.copy()
    out["split"] = "test"
    out.loc[out.index <= val_cut, "split"] = "val"
    out.loc[out.index <= train_cut, "split"] = "train"
    return out


def build_ml_arrays(frames: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, dict[str, np.ndarray], dict]:
    if BENCHMARK_SYMBOL not in frames:
        raise ValueError(f"Missing benchmark '{BENCHMARK_SYMBOL}' in fetched bars.")

    bench_df = frames[BENCHMARK_SYMBOL]
    regimes = RegimeAndTargetLabeler.label_regimes(bench_df)

    rows = []
    for sym, raw in frames.items():
        if sym == BENCHMARK_SYMBOL or raw.empty:
            continue
        feat = MLFeatureBuilder.build_features(sym, raw, bench_df)
        feat = RegimeAndTargetLabeler.add_targets(feat)
        joined = feat.join(
            regimes[["spy_spread_200", "spy_vol_20d", "market_regime", "market_regime_id"]],
            how="inner",
        )
        rows.append(joined)

    full = pd.concat(rows, axis=0).sort_index()
    full.index.name = "date"

    # Drop rows with missing features or future target NaNs
    required = list(dict.fromkeys(FEATURE_COLUMNS + ["forward_return", TARGET_COLUMN]))
    full = full.dropna(subset=required)
    full = split_chronologically(full)

    # Fit scaler strictly on training split to prevent lookahead leakage
    scale_cols = [c for c in FEATURE_COLUMNS if c != "market_regime_id"]
    train_mask = full["split"] == "train"
    val_mask = full["split"] == "val"
    test_mask = full["split"] == "test"

    scaler = StandardScaler()
    scaler.fit(full.loc[train_mask, scale_cols].to_numpy(dtype=np.float64))

    def transform_split(mask: pd.Series) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        sub = full.loc[mask]
        scaled = scaler.transform(sub[scale_cols].to_numpy(dtype=np.float64))
        regime_col = sub[["market_regime_id"]].to_numpy(dtype=np.float64)
        X = np.hstack([scaled, regime_col]).astype(np.float32)
        y = sub[TARGET_COLUMN].to_numpy(dtype=np.int64)
        reg = sub["market_regime_id"].to_numpy(dtype=np.int64)
        return X, y, reg

    X_train, y_train, reg_train = transform_split(train_mask)
    X_val, y_val, reg_val = transform_split(val_mask)
    X_test, y_test, reg_test = transform_split(test_mask)

    arrays = {
        "X_train": X_train,
        "y_train": y_train,
        "reg_train": reg_train,
        "X_val": X_val,
        "y_val": y_val,
        "reg_val": reg_val,
        "X_test": X_test,
        "y_test": y_test,
        "reg_test": reg_test,
    }

    meta = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_samples": int(len(full)),
        "symbols": sorted(full["symbol"].unique().tolist()),
        "date_range": [str(full.index.min().date()), str(full.index.max().date())],
        "feature_order": scale_cols + ["market_regime_id"],
        "scaler_mean": {col: float(m) for col, m in zip(scale_cols, scaler.mean_)},
        "scaler_scale": {col: float(s) for col, s in zip(scale_cols, scaler.scale_)},
        "splits": {
            "train": {"samples": int(len(y_train)), "pos_rate": round(float(y_train.mean()), 4)},
            "val": {"samples": int(len(y_val)), "pos_rate": round(float(y_val.mean()), 4)},
            "test": {"samples": int(len(y_test)), "pos_rate": round(float(y_test.mean()), 4)},
        },
        "regime_counts": {k: int(v) for k, v in full["market_regime"].value_counts().to_dict().items()},
    }
    return full, arrays, meta


def main() -> None:
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    fetcher = AlpacaBarFetcher()
    frames = fetcher.fetch_bars(DEFAULT_SYMBOLS, lookback_years=LOOKBACK_YEARS)
    full_df, arrays, meta = build_ml_arrays(frames)

    full_df.to_parquet(PROCESSED_DATA_DIR / "ml_features_labeled.parquet", index=True)
    np.savez_compressed(PROCESSED_DATA_DIR / "ml_splits.npz", **arrays)
    with open(PROCESSED_DATA_DIR / "ml_metadata.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    print("ML dataset built successfully:")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
