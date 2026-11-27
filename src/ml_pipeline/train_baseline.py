import json
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import TimeSeriesSplit
from .config import PROCESSED_DATA_DIR

REGIME_NAMES = {0: "bear", 1: "neutral", 2: "bull"}


def main() -> None:
    npz_path = PROCESSED_DATA_DIR / "ml_splits.npz"
    if not npz_path.exists():
        raise FileNotFoundError(f"Run build_dataset first; missing {npz_path}")

    data = np.load(npz_path)
    X_train, y_train = data["X_train"], data["y_train"]
    X_val, y_val, reg_val = data["X_val"], data["y_val"], data["reg_val"]
    X_test, y_test, reg_test = data["X_test"], data["y_test"], data["reg_test"]

    tscv = TimeSeriesSplit(n_splits=5)
    cv_aucs = []
    for tr_idx, va_idx in tscv.split(X_train):
        clf = HistGradientBoostingClassifier(max_depth=4, learning_rate=0.05, max_iter=150, random_state=42)
        clf.fit(X_train[tr_idx], y_train[tr_idx])
        probs = clf.predict_proba(X_train[va_idx])[:, 1]
        cv_aucs.append(float(roc_auc_score(y_train[va_idx], probs)))

    model = HistGradientBoostingClassifier(max_depth=4, learning_rate=0.05, max_iter=200, random_state=42)
    model.fit(X_train, y_train)

    val_probs = model.predict_proba(X_val)[:, 1]
    test_probs = model.predict_proba(X_test)[:, 1]

    report = {
        "cv_5fold_roc_auc_mean": round(float(np.mean(cv_aucs)), 4),
        "val_roc_auc": round(float(roc_auc_score(y_val, val_probs)), 4),
        "val_acc@0.5": round(float(accuracy_score(y_val, (val_probs >= 0.5).astype(int))), 4),
        "test_roc_auc": round(float(roc_auc_score(y_test, test_probs)), 4),
        "test_acc@0.5": round(float(accuracy_score(y_test, (test_probs >= 0.5).astype(int))), 4),
        "test_by_regime": {},
    }

    for rid, rname in REGIME_NAMES.items():
        mask = reg_test == rid
        if np.sum(mask) > 10 and len(np.unique(y_test[mask])) > 1:
            report["test_by_regime"][rname] = {
                "samples": int(np.sum(mask)),
                "roc_auc": round(float(roc_auc_score(y_test[mask], test_probs[mask])), 4),
            }

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
