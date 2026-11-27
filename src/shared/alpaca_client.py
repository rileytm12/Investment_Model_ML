import os
from datetime import datetime, timedelta, timezone
from typing import List, Dict
import pandas as pd

try:
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame
    from alpaca.data.enums import DataFeed
    from alpaca.trading.client import TradingClient
    from alpaca.trading.requests import MarketOrderRequest
    from alpaca.trading.enums import OrderSide, TimeInForce
    ALPACA_AVAILABLE = True
except ImportError:
    ALPACA_AVAILABLE = False


class AlpacaBridge:
    """
    Unified wrapper around Alpaca Market Data (IEX feed with 20-min trailing buffer)
    and Alpaca Trading API (defaults safely to paper trading unless ALPACA_PAPER=false).
    """

    def __init__(self):
        self.api_key = os.getenv("ALPACA_KEY") or os.getenv("APCA_API_KEY_ID", "")
        self.api_secret = os.getenv("ALPACA_SECRET") or os.getenv("APCA_API_SECRET_KEY", "")
        self.paper = os.getenv("ALPACA_PAPER", "true").lower() != "false"

        if ALPACA_AVAILABLE and self.api_key and self.api_secret:
            self.data_client = StockHistoricalDataClient(self.api_key, self.api_secret)
            self.trading_client = TradingClient(self.api_key, self.api_secret, paper=self.paper)
        else:
            self.data_client = None
            self.trading_client = None

    @property
    def is_configured(self) -> bool:
        return self.data_client is not None and self.trading_client is not None

    def fetch_daily_bars(self, symbols: List[str], lookback_years: int = 10) -> pd.DataFrame:
        if not self.is_configured:
            raise RuntimeError("Alpaca credentials or alpaca-py not configured.")

        # 20-minute trailing buffer to comply with free IEX feed delay restrictions
        end_dt = datetime.now(timezone.utc) - timedelta(minutes=20)
        start_dt = end_dt - timedelta(days=int(lookback_years * 365.25))

        request = StockBarsRequest(
            symbol_or_symbols=symbols,
            timeframe=TimeFrame.Day,
            start=start_dt,
            end=end_dt,
            feed=DataFeed.IEX,
        )
        bars = self.data_client.get_stock_bars(request).df
        if bars.empty:
            return pd.DataFrame()
        bars = bars.reset_index()
        bars["timestamp"] = pd.to_datetime(bars["timestamp"], utc=True)
        return bars.sort_values(["symbol", "timestamp"]).reset_index(drop=True)

    def get_latest_prices(self, symbols: List[str]) -> Dict[str, float]:
        if not self.is_configured or not symbols:
            return {}
        end_dt = datetime.now(timezone.utc) - timedelta(minutes=20)
        start_dt = end_dt - timedelta(days=5)
        request = StockBarsRequest(
            symbol_or_symbols=symbols,
            timeframe=TimeFrame.Day,
            start=start_dt,
            end=end_dt,
            feed=DataFeed.IEX,
        )
        bars = self.data_client.get_stock_bars(request).df
        if bars.empty:
            return {}
        bars = bars.reset_index().sort_values("timestamp")
        latest = bars.groupby("symbol")["close"].last()
        return {sym: float(px) for sym, px in latest.items()}

    def get_account_summary(self) -> Dict[str, float]:
        if not self.is_configured:
            return {"equity": 0.0, "cash": 0.0, "buying_power": 0.0}
        acct = self.trading_client.get_account()
        return {
            "equity": float(acct.equity),
            "cash": float(acct.cash),
            "buying_power": float(acct.buying_power),
        }

    def submit_market_order(self, symbol: str, qty: float, side: str) -> Dict[str, str]:
        if not self.is_configured:
            return {"status": "SIMULATED_NO_CREDS", "symbol": symbol, "side": side, "qty": str(qty)}
        order_side = OrderSide.BUY if side.upper() == "BUY" else OrderSide.SELL
        req = MarketOrderRequest(
            symbol=symbol,
            qty=round(qty, 4),
            side=order_side,
            time_in_force=TimeInForce.DAY,
        )
        order = self.trading_client.submit_order(order_data=req)
        return {"status": str(order.status), "id": str(order.id), "symbol": symbol, "side": side}
