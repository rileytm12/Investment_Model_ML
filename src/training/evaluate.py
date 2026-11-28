from pathlib import Path
import joblib
import numpy as np
from config.strategy_config import STRATEGY_CFG


def evaluate_model(
    model_path: str,
    processed_dir: str = "data/processed",
    split_prefix: str = "test",
    fee_bps: float = 2.0,
) -> dict:
    proc_path = Path(processed_dir)
    data = np.load(proc_path / "ml_splits.npz", allow_pickle=True)
    model = joblib.load(model_path)

    X = data[f"X_{split_prefix}"]
    regimes = data[f"regime_{split_prefix}"] if f"regime_{split_prefix}" in data else np.ones(len(X), dtype=int)
    realized_ret = (
        data[f"ret_48h_{split_prefix}"]
        if f"ret_48h_{split_prefix}" in data
        else np.where(data[f"y_{split_prefix}"] > 0, 0.012, -0.008)
    )

    probs = model.predict_proba(X)[:, 1]
    round_trip_cost = (fee_bps * 2.0) / 10000.0

    in_allowed_regime = np.isin(regimes, STRATEGY_CFG.allowed_entry_regimes)
    entered = (probs >= STRATEGY_CFG.min_entry_probability) & in_allowed_regime
    trade_returns = []

    for take_trade, raw_ret in zip(entered, realized_ret):
        if not take_trade:
            continue
        if raw_ret >= STRATEGY_CFG.target_profit_min:
            capped = min(raw_ret, STRATEGY_CFG.target_profit_max)
        elif raw_ret <= -STRATEGY_CFG.stop_loss_pct:
            capped = -STRATEGY_CFG.stop_loss_pct
        else:
            capped = raw_ret
        trade_returns.append(capped - round_trip_cost)

    arr = np.array(trade_returns, dtype=float)
    wins = arr[arr > 0] if len(arr) > 0 else np.array([])
    cum_curve = np.cumprod(1.0 + arr) if len(arr) > 0 else np.array([1.0])
    peaks = np.maximum.accumulate(cum_curve)
    drawdowns = (cum_curve - peaks) / peaks

    regime_breakdown = {}
    for code, name in STRATEGY_CFG.regime_map.items():
        mask = entered & (regimes == code)
        if np.any(mask):
            r_rets = (
                np.clip(realized_ret[mask], -STRATEGY_CFG.stop_loss_pct, STRATEGY_CFG.target_profit_max)
                - round_trip_cost
            )
            regime_breakdown[name] = {
                "trades": int(np.sum(mask)),
                "win_rate": float(np.mean(r_rets > 0)),
                "avg_return": float(np.mean(r_rets)),
            }
        else:
            regime_breakdown[name] = {"trades": 0, "win_rate": 0.0, "avg_return": 0.0}

    allowed_probs = probs[in_allowed_regime] if np.any(in_allowed_regime) else probs

    return {
        "split": split_prefix,
        "total_signals": int(np.sum(entered)),
        "win_rate": float(len(wins) / len(arr)) if len(arr) > 0 else 0.0,
        "expectancy": float(np.mean(arr)) if len(arr) > 0 else 0.0,
        "cumulative_return": float(cum_curve[-1] - 1.0),
        "max_drawdown": float(abs(np.min(drawdowns))) if len(drawdowns) > 0 else 0.0,
        "by_regime": regime_breakdown,
        "prob_diagnostics": {
            "min_entry_probability": float(STRATEGY_CFG.min_entry_probability),
            "allowed_regime_rows": int(np.sum(in_allowed_regime)),
            "max_prob": float(np.max(allowed_probs)) if len(allowed_probs) else 0.0,
            "p95_prob": float(np.percentile(allowed_probs, 95)) if len(allowed_probs) else 0.0,
            "p99_prob": float(np.percentile(allowed_probs, 99)) if len(allowed_probs) else 0.0,
        },
    }
