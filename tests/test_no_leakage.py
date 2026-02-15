from __future__ import annotations

import pandas as pd

from ti_factory.features.compute import compute_indicators
from ti_factory.features.registry import IndicatorCatalog


def test_no_lookahead_warmup_nans() -> None:
    ts = pd.date_range("2024-01-01", periods=10, freq="D", tz="UTC")
    prices = pd.DataFrame(
        {
            "ticker": ["AAA"] * 10,
            "timestamp": ts,
            "open": [10 + i for i in range(10)],
            "high": [11 + i for i in range(10)],
            "low": [9 + i for i in range(10)],
            "close": [10 + i for i in range(10)],
            "adj_close": [10 + i for i in range(10)],
            "volume": [100] * 10,
        }
    )
    returns = prices[["ticker", "timestamp"]].copy()
    returns["ret_1"] = prices["close"].pct_change()

    cat = IndicatorCatalog(
        {
            "version": "v1",
            "trend": {"sma": [5], "ema": [5], "macd": {"fast": 3, "slow": 5, "signal": 2}},
            "momentum": {"rsi": [5], "stochastic": {"k": 5, "d": 3, "smooth": 3}, "williams_r": [5], "roc": [5]},
            "volatility": {"atr": [5], "bbands": {"period": 5, "std": 2}},
            "volume": {"obv": True, "mfi": [5]},
            "return_derived": {"include_upstream_returns": [1], "rolling_vol": [5]},
        }
    )

    out = compute_indicators(prices, returns, cat, "adj_close")
    assert pd.isna(out["sma_5"].iloc[0])
    assert pd.isna(out["roc_5"].iloc[4])
    assert not out[["ticker", "timestamp"]].duplicated().any()
