from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class StrategyConfig:
    # Target & holding rules for fast-turnover, low-margin trades
    target_profit_min: float = 0.010       # 1.0% minimum profit target
    target_profit_max: float = 0.015       # 1.5% maximum profit target
    max_auto_hold_hours: int = 48          # 48-hour primary turnover window
    human_review_hold_days: int = 7        # Require human approval before selling at 7 days
    stop_loss_pct: float = 0.015           # Hard stop guard for low-margin setups

    # Low-beta S&P 500 filtering & entry thresholds
    max_beta: float = 0.85                 # Target low-beta equities
    max_positions: int = 8                 # 5-10 active low-beta names
    max_position_weight: float = 0.12
    min_entry_probability: float = 0.56    # Model probability of hitting 1%-1.5% within 48h

    # Regime encoding (0 = bear, 1 = neutral, 2 = bull)
    regime_map: dict = field(default_factory=lambda: {
        0: "bear",
        1: "neutral",
        2: "bull",
    })
    allowed_entry_regimes: List[int] = field(default_factory=lambda: [1, 2])

    # Champion vs. Challenger promotion thresholds
    min_challenger_win_rate: float = 0.52
    min_challenger_expectancy: float = 0.0015  # +0.15% net expected move per trade
    max_allowed_drawdown: float = 0.08

    # Briefings (06:00 and 21:00)
    briefing_slots: List[str] = field(default_factory=lambda: ["06:00", "21:00"])


STRATEGY_CFG = StrategyConfig()
