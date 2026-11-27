
from pathlib import Path
import json


def generate_briefing(slot: str = "06:00", state_file: str = "data/state/positions_state.json") -> str:
    path = Path(state_file)
    state = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    recent_trades = state.get("recent_trades", [])[-10:]
    open_positions = state.get("open_positions", [])
    approvals = state.get("pending_human_approvals", [])
    daily_pnl = state.get("daily_pnl_pct", 0.0)
    overall_pnl = state.get("overall_pnl_pct", 0.0)

    daily_dir = "POSITIVE (+)" if daily_pnl > 0 else ("NEGATIVE (-)" if daily_pnl < 0 else "FLAT (0.00%)")

    lines = [
        f"=== PORTFOLIO BRIEFING ({slot}) ===",
        f"Daily Performance: {daily_dir} | {daily_pnl:+.2%}",
        f"Overall Performance: {overall_pnl:+.2%}",
        "",
        "Recent Trades & Traded Amounts:",
    ]
    if not recent_trades:
        lines.append("  - None recorded in current state.")
    else:
        for t in recent_trades:
            amt = t.get("notional_usd", round(t.get("entry_price", 0.0) * t.get("qty", 0.0), 2))
            lines.append(
                f"  - {t.get('symbol')}: amount=${amt:,.2f} | entry=${t.get('entry_price', 0):.2f} -> "
                f"exit=${t.get('exit_price', 0):.2f} ({t.get('realized_pnl_pct', 0):+.2%}, {t.get('exit_reason')})"
            )

    lines.append("")
    lines.append("Complete Asset Breakdown (Open Positions):")
    if not open_positions:
        lines.append("  - 100% Cash / No active equity positions.")
    else:
        for p in open_positions:
            flag = " [7D HUMAN APPROVAL REQUIRED]" if p.get("awaiting_human_sell_approval") else ""
            lines.append(
                f"  - {p.get('symbol')}: qty={p.get('qty', 0)}, entry=${p.get('entry_price', 0):.2f}, "
                f"opened={p.get('opened_at')}, prob={p.get('entry_prob', 0):.2%}{flag}"
            )

    if approvals:
        lines.append("")
        lines.append("Action Required (7-Day Holding Limit Reached):")
        for a in approvals:
            lines.append(f"  - {a.get('message')}")

    return chr(10).join(lines)


if __name__ == "__main__":
    print(generate_briefing())
