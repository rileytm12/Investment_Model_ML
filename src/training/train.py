from pathlib import Path
import json
import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import log_loss, roc_auc_score


def load_splits(processed_dir: Path):
    splits_path = processed_dir / "ml_splits.npz"
    meta_path = processed_dir / "ml_metadata.json"
    data = np.load(splits_path, allow_pickle=True)
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    return data, meta


def train_challenger(
    processed_dir: str = "data/processed",
    candidate_dir: str = "models/candidate",
    random_state: int = 42,
) -> dict:
    proc_path = Path(processed_dir)
    out_path = Path(candidate_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    data, meta = load_splits(proc_path)
    X_train, X_val = data["X_train"], data["X_val"]
    y_train, y_val = data["y_train"], data["y_val"]

    feature_names = meta.get("feature_names") or [f"f_{i}" for i in range(X_train.shape[1])]

    # Recency sample weighting so newer market regimes carry higher priority
    n_train = len(X_train)
    sample_weight = np.linspace(0.5, 1.5, n_train)

    model = HistGradientBoostingClassifier(
        max_iter=250,
        learning_rate=0.04,
        max_leaf_nodes=23,
        min_samples_leaf=40,
        l2_regularization=1.5,
        early_stopping=True,
        validation_fraction=0.15,
        random_state=random_state,
    )
    model.fit(X_train, y_train, sample_weight=sample_weight)

    val_probs = model.predict_proba(X_val)[:, 1]
    metrics = {
        "val_roc_auc": float(roc_auc_score(y_val, val_probs)) if len(np.unique(y_val)) > 1 else 0.5,
        "val_log_loss": float(log_loss(y_val, val_probs, labels=[0, 1])),
        "train_samples": int(n_train),
        "val_samples": int(len(X_val)),
        "feature_names": feature_names,
    }

    joblib.dump(model, out_path / "model.joblib")
    (out_path / "train_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


if __name__ == "__main__":
    print(json.dumps(train_challenger(), indent=2))
