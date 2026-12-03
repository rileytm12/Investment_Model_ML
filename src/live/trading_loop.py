from pathlib import Path
from datetime import datetime, timezone
import json
import joblib
import numpy as np
import pandas as pd
from config.strategy_config import STRATEGY_CFG
from src.ml_pipeline.config import PIPELINE_CFG
from src.ml_pipeline.fetcher import fetch_historical_data
from src.ml_pipeline.features import build_feature_panel, FEATURE_COLUMNS
from src.ml_pipeline.regime_labeler import classify_benchmark_regimes
from src.live.risk_manager import evaluate_open_position
from src.shared.alpaca_client import AlpacaBridge


def load_state(state_path: Path) -> dict:
    if not state_path.exists():
        return {
            "open_positions": [],
            "recent_trades": [],
            "pending_human_approvals": [],
            "daily_pnl_pct": 0.0,
            "overall_pnl_pct": 0.0,
        }
    return json.loads(state_path.read_text(encoding="utf-8"))


def save_state(state_path: Path, state: dict) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(state, indent=2), encoding="utf-8")


def prepare_live_inference_inputs() -> tuple[dict[str, float], dict[str, np.ndarray], int]:
    """Computes the exact same feature vectors used in training for live inference."""
    raw_df = fetch_historical_data(lookback_years=2)
    regimes_df = classify_benchmark_regimes(raw_df, benchmark_symbol=PIPELINE_CFG.benchmark_symbol)
    current_regime = int(regimes_df.sort_values("timestamp")["regime"].iloc[-1])

    panel = build_feature_panel(raw_df)
    latest_rows = panel.sort_values("timestamp").groupby("symbol").last().reset_index()
    latest_rows = latest_rows[latest_rows["rolling_beta_60d"] <= STRATEGY_CFG.max_beta]
    latest_rows = latest_rows.dropna(subset=FEATURE_COLUMNS)

    latest_prices = {row["symbol"]: float(row["close"]) for _, row in latest_rows.iterrows()}
    candidate_features = {
        row["symbol"]: row[FEATURE_COLUMNS].to_numpy(dtype=np.float32)
        for _, row in latest_rows.iterrows()
    }
    return latest_prices, candidate_features, current_regime


def run_cycle(
    champion_model_path: str = "models/champion/model.joblib",
    state_file: str = "data/state/positions_state.json",
) -> dict:
    now = datetime.now(timezone.utc)
    state_path = Path(state_file)
    state = load_state(state_path)
    bridge = AlpacaBridge()

    latest_prices, candidate_features, current_regime = prepare_live_inference_inputs()
    live_quotes = bridge.get_latest_prices(list(latest_prices.keys()))
    latest_prices.update(live_quotes)

    remaining_positions = []
    pending_approvals = []

    for pos in state.get("open_positions", []):
        sym = pos["symbol"]
        px = latest_prices.get(sym, pos["entry_price"])
        decision = evaluate_open_position(pos, px, now=now)

        if decision["action"] == "NEEDS_HUMAN_APPROVAL_7D":
            pos["awaiting_human_sell_approval"] = True
            pending_approvals.append(decision)
            remaining_positions.append(pos)
        elif decision["action"] in {"TAKE_PROFIT_EXIT", "STOP_LOSS_EXIT", "MAX_48H_EXIT"}:
            order_resp = bridge.submit_market_order(sym, pos.get("qty", 1.0), "SELL")
            closed = {
                **pos,
                "exit_price": px,
                "exit_reason": decision["action"],
                "closed_at": now.isoformat(),
                "realized_pnl_pct": decision["pnl_pct"],
                "order_status": order_resp.get("status"),
            }
            state["recent_trades"].append(closed)
            state["daily_pnl_pct"] = round(state.get("daily_pnl_pct", 0.0) + decision["pnl_pct"], 6)
            state["overall_pnl_pct"] = round(state.get("overall_pnl_pct", 0.0) + decision["pnl_pct"], 6)
        else:
            remaining_positions.append(pos)

    state["open_positions"] = remaining_positions
    state["pending_human_approvals"] = pending_approvals

    model_file = Path(champion_model_path)
    entries_taken = []
    if (
        model_file.exists()
        and current_regime in STRATEGY_CFG.allowed_entry_regimes
        and len(state["open_positions"]) < STRATEGY_CFG.max_positions
    ):
        model = joblib.load(model_file)
        acct = bridge.get_account_summary()
        equity = acct["equity"] if acct["equity"] > 0 else 10000.0
        target_notional = equity * STRATEGY_CFG.max_position_weight

        scored = []
        for sym, feat_vec in candidate_features.items():
            if any(p["symbol"] == sym for p in state["open_positions"]):
                continue
            prob = float(model.predict_proba(feat_vec.reshape(1, -1))[0, 1])
            if prob >= STRATEGY_CFG.min_entry_probability and sym in latest_prices:
                scored.append((prob, sym))

        scored.sort(reverse=True)
        for prob, sym in scored:
            if len(state["open_positions"]) >= STRATEGY_CFG.max_positions:
                break
            entry_px = float(latest_prices[sym])
            qty = round(target_notional / entry_px, 4)
            order_resp = bridge.submit_market_order(sym, qty, "BUY")
            new_pos = {
                "symbol": sym,
                "qty": qty,
                "notional_usd": round(qty * entry_px, 2),
                "entry_price": entry_px,
                "opened_at": now.isoformat(),
                "entry_prob": round(prob, 4),
                "target_band": [STRATEGY_CFG.target_profit_min, STRATEGY_CFG.target_profit_max],
                "awaiting_human_sell_approval": False,
                "order_status": order_resp.get("status"),
            }
            state["open_positions"].append(new_pos)
            entries_taken.append(new_pos)

    save_state(state_path, state)
    return {
        "timestamp": now.isoformat(),
        "current_regime": STRATEGY_CFG.regime_map.get(current_regime, "unknown"),
        "entries_taken": len(entries_taken),
        "open_positions": len(state["open_positions"]),
        "pending_human_approvals": len(pending_approvals),
    }


if __name__ == "__main__":
    print(json.dumps(run_cycle(), indent=2))
