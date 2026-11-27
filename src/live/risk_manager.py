from datetime import datetime, timezone
from typing import Dict, Any
from config.strategy_config import STRATEGY_CFG


def parse_iso_dt(ts: str) -> datetime:
    dt = datetime.fromisoformat(ts)
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def evaluate_open_position(position: Dict[str, Any], current_price: float, now: datetime | None = None) -> Dict[str, Any]:
    """
    Enforces fast-turnover exits and human-in-the-loop oversight:
      - 'NEEDS_HUMAN_APPROVAL_7D': blocks automated sell once 7-day holding limit is reached
      - 'TAKE_PROFIT_EXIT': triggers when profit hits 1.0% - 1.5% target band
      - 'STOP_LOSS_EXIT': triggers at -1.5% hard stop
      - 'MAX_48H_EXIT': triggers when 48h primary turnover window expires
      - 'HOLD': retain position
    """
    now = now or datetime.now(timezone.utc)
    entry_price = float(position["entry_price"])
    opened_at = parse_iso_dt(position["opened_at"])
    hours_held = (now - opened_at).total_seconds() / 3600.0
    days_held = hours_held / 24.0
    pnl_pct = (current_price - entry_price) / entry_price

    if days_held >= STRATEGY_CFG.human_review_hold_days:
        return {
            "action": "NEEDS_HUMAN_APPROVAL_7D",
            "requires_human_confirmation": True,
            "days_held": round(days_held, 2),
            "pnl_pct": round(pnl_pct, 4),
            "message": (
                f"Position {position['symbol']} has reached {days_held:.1f} days "
                f"(P&L: {pnl_pct:.2%}). Confer with user before selling."
            ),
        }

    if pnl_pct >= STRATEGY_CFG.target_profit_min:
        return {
            "action": "TAKE_PROFIT_EXIT",
            "requires_human_confirmation": False,
            "hours_held": round(hours_held, 2),
            "pnl_pct": round(pnl_pct, 4),
        }

    if pnl_pct <= -STRATEGY_CFG.stop_loss_pct:
        return {
            "action": "STOP_LOSS_EXIT",
            "requires_human_confirmation": False,
            "hours_held": round(hours_held, 2),
            "pnl_pct": round(pnl_pct, 4),
        }

    if hours_held >= STRATEGY_CFG.max_auto_hold_hours:
        return {
            "action": "MAX_48H_EXIT",
            "requires_human_confirmation": False,
            "hours_held": round(hours_held, 2),
            "pnl_pct": round(pnl_pct, 4),
        }

    return {
        "action": "HOLD",
        "requires_human_confirmation": False,
        "hours_held": round(hours_held, 2),
        "pnl_pct": round(pnl_pct, 4),
    }
