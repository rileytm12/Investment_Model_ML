import os
from dataclasses import dataclass, field
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

ALPACA_KEY = os.getenv("ALPACA_KEY") or os.getenv("APCA_API_KEY_ID")
ALPACA_SECRET = os.getenv("ALPACA_SECRET") or os.getenv("APCA_API_SECRET_KEY")
LOOKBACK_YEARS = int(os.getenv("LOOKBACK_YEARS", "10"))

BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"

BENCHMARK_SYMBOL = "SPY"

# Low-beta / defensive + core large-cap equities across sectors
DEFAULT_SYMBOLS = [
    "PG", "KO", "PEP", "WMT", "COST", "JNJ", "MRK", "ABT", "TMO",
    "DUK", "SO", "NEE", "XOM", "CVX", "WM", "HON", "UNP", "BRK.B",
    "MSFT", "AAPL", "IBM", "CSCO", "V", "MA", "PGR"
]

# Feature & Indicator Windows
SMA_SHORT_WINDOW = 20
SMA_MEDIUM_WINDOW = 60
SMA_LONG_WINDOW = 200
BETA_WINDOW = 90
VOLATILITY_WINDOW = 20
ADF_WINDOW = 60
ADF_STEP = 5

# Target Definition (2-day forward horizon & 1.25% rebound threshold)
FORWARD_DAYS = 2
TARGET_RETURN_THRESHOLD = 0.0125

# Benchmark Regime Thresholds (backward-looking on SPY)
BULL_SPREAD_200 = 0.02
BEAR_SPREAD_200 = -0.02
BEAR_DRAWDOWN_252 = -0.10
BULL_MOM_60 = 0.03

# Chronological Splits (strictly ordered in time to prevent leakage)
TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15

FEATURE_COLUMNS = [
    "return_1d",
    "return_2d",
    "volatility_20d",
    "dist_sma_20",
    "dist_sma_60",
    "dist_sma_200",
    "z_score_20",
    "z_score_60",
    "volume_z_20",
    "beta_90d",
    "rel_strength_20d",
    "adf_pvalue_60d",
    "spy_spread_200",
    "spy_vol_20d",
    "market_regime_id",
]

TARGET_COLUMN = "target_rebound"


@dataclass(frozen=True)
class PipelineConfig:
    default_lookback_years: int = LOOKBACK_YEARS
    universe_symbols: list[str] = field(default_factory=lambda: DEFAULT_SYMBOLS)
    benchmark_symbol: str = BENCHMARK_SYMBOL


PIPELINE_CFG = PipelineConfig()

