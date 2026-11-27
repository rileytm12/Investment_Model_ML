import json
import numpy as np
import pandas as pd
from .config import FEATURE_COLUMNS, PROCESSED_DATA_DIR, TARGET_COLUMN


def main() -> None:
    parquet_path = PROCESSED_DATA_DIR / "ml_features_labeled.parquet"
    npz_path = PROCESSED_DATA_DIR / "ml_splits.npz"
    meta_path = PROCESSED_DATA_DIR / "ml_metadata.json"

    for p in (parquet_path, npz_path, meta_path):
        if not p.exists():
            raise FileNotFoundError(f"Missing expected artifact: {p}")

    df = pd.read_parquet(parquet_path)
    if df.empty:
        raise ValueError("ml_features_labeled.parquet is empty.")

    missing_cols = [c for c in FEATURE_COLUMNS + [TARGET_COLUMN, "split"] if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    if df[FEATURE_COLUMNS + [TARGET_COLUMN]].isna().any().any():
        raise ValueError("Found NaN values in feature or target columns.")

    # Verify strict chronological ordering across train -> val -> test
    train_max = df.loc[df["split"] == "train"].index.max()
    val_min = df.loc[df["split"] == "val"].index.min()
    val_max = df.loc[df["split"] == "val"].index.max()
    test_min = df.loc[df["split"] == "test"].index.min()

    if not (train_max < val_min and val_max < test_min):
        raise ValueError(
            f"Temporal leakage detected: train_max={train_max}, val=({val_min}..{val_max}), test_min={test_min}"
        )

    arrays = np.load(npz_path)
    for key in ("X_train", "y_train", "X_val", "y_val", "X_test", "y_test"):
        if key not in arrays or arrays[key].shape[0] == 0:
            raise ValueError(f"Invalid or empty array '{key}' in ml_splits.npz")

    with open(meta_path, "r", encoding="utf-8") as f:
        meta = json.load(f)

    summary = {
        "status": "ok",
        "total_rows": int(len(df)),
        "train_rows": int(arrays["X_train"].shape[0]),
        "val_rows": int(arrays["X_val"].shape[0]),
        "test_rows": int(arrays["X_test"].shape[0]),
        "n_features": int(arrays["X_train"].shape[1]),
        "created_at_utc": meta.get("created_at_utc"),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
