from __future__ import annotations

import pandas as pd

from ti_factory.features.compute import compute_indicators
from ti_factory.features.registry import IndicatorCatalog


def test_indicators_smoke() -> None:
    ts = pd.date_range("2024-01-01", periods=80, freq="D", tz="UTC")
    prices = pd.DataFrame(
        {
            "ticker": ["AAA"] * len(ts),
            "timestamp": ts,
            "open": [100 + i for i in range(len(ts))],
            "high": [101 + i for i in range(len(ts))],
            "low": [99 + i for i in range(len(ts))],
            "close": [100 + i for i in range(len(ts))],
            "adj_close": [100 + i for i in range(len(ts))],
            "volume": [1000 + i for i in range(len(ts))],
        }
    )
    returns = prices[["ticker", "timestamp"]].copy()
    returns["ret_1"] = prices["close"].pct_change()

    cat = IndicatorCatalog(
        {
            "version": "v1",
            "trend": {"sma": [5, 10], "ema": [5, 10], "macd": {"fast": 12, "slow": 26, "signal": 9}},
            "momentum": {"rsi": [14], "stochastic": {"k": 14, "d": 3, "smooth": 3}, "williams_r": [14], "roc": [5]},
            "volatility": {"atr": [14], "bbands": {"period": 20, "std": 2}},
            "volume": {"obv": True, "mfi": [14]},
            "return_derived": {"include_upstream_returns": [1], "rolling_vol": [10]},
        }
    )

    out = compute_indicators(prices, returns, cat, "adj_close")
    assert "sma_5" in out.columns
    assert "ema_10" in out.columns
    assert "macd_12_26" in out.columns
    assert "rsi_14" in out.columns
    assert "atr_14" in out.columns
    assert "obv" in out.columns
    assert "rolling_vol_10" in out.columns
