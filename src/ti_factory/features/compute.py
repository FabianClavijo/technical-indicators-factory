from __future__ import annotations

from typing import Any, Dict

import numpy as np
import pandas as pd

from ti_factory.features.registry import IndicatorCatalog
from ti_factory.features.transforms import compute_atr, compute_rsi, ensure_sorted


def compute_indicators(df_prices: pd.DataFrame, df_returns: pd.DataFrame, catalog: IndicatorCatalog, price_field_used: str) -> pd.DataFrame:
    prices = ensure_sorted(df_prices)
    out = prices[["ticker", "timestamp"]].copy()

    cfg = catalog.payload

    grp = prices.groupby("ticker", sort=False)
    price = prices[price_field_used]

    for w in cfg.get("trend", {}).get("sma", []):
        out[f"sma_{w}"] = grp[price_field_used].transform(lambda s: s.rolling(int(w), min_periods=int(w)).mean())

    for w in cfg.get("trend", {}).get("ema", []):
        out[f"ema_{w}"] = grp[price_field_used].transform(lambda s: s.ewm(span=int(w), adjust=False, min_periods=int(w)).mean())

    macd_cfg: Dict[str, Any] = cfg.get("trend", {}).get("macd", {})
    fast = int(macd_cfg.get("fast", 12))
    slow = int(macd_cfg.get("slow", 26))
    sig = int(macd_cfg.get("signal", 9))
    ema_fast = grp[price_field_used].transform(lambda s: s.ewm(span=fast, adjust=False, min_periods=fast).mean())
    ema_slow = grp[price_field_used].transform(lambda s: s.ewm(span=slow, adjust=False, min_periods=slow).mean())
    out[f"macd_{fast}_{slow}"] = ema_fast - ema_slow
    out[f"macd_signal_{sig}"] = out[f"macd_{fast}_{slow}"].groupby(prices["ticker"], sort=False).transform(
        lambda s: s.ewm(span=sig, adjust=False, min_periods=sig).mean()
    )
    out["macd_hist"] = out[f"macd_{fast}_{slow}"] - out[f"macd_signal_{sig}"]

    for w in cfg.get("momentum", {}).get("rsi", []):
        out[f"rsi_{w}"] = grp[price_field_used].transform(lambda s: compute_rsi(s, int(w)))

    stoch_cfg = cfg.get("momentum", {}).get("stochastic", {"k": 14, "d": 3, "smooth": 3})
    k = int(stoch_cfg.get("k", 14))
    d = int(stoch_cfg.get("d", 3))
    smooth = int(stoch_cfg.get("smooth", 3))
    low_k = grp["low"].transform(lambda s: s.rolling(k, min_periods=k).min())
    high_k = grp["high"].transform(lambda s: s.rolling(k, min_periods=k).max())
    k_raw = 100 * (price - low_k) / (high_k - low_k).replace(0, np.nan)
    out[f"stoch_k_{k}"] = k_raw.groupby(prices["ticker"], sort=False).transform(lambda s: s.rolling(smooth, min_periods=smooth).mean())
    out[f"stoch_d_{k}_{d}"] = out[f"stoch_k_{k}"].groupby(prices["ticker"], sort=False).transform(
        lambda s: s.rolling(d, min_periods=d).mean()
    )

    for w in cfg.get("momentum", {}).get("williams_r", []):
        n = int(w)
        hh = grp["high"].transform(lambda s: s.rolling(n, min_periods=n).max())
        ll = grp["low"].transform(lambda s: s.rolling(n, min_periods=n).min())
        out[f"williams_r_{n}"] = -100 * (hh - price) / (hh - ll).replace(0, np.nan)

    for w in cfg.get("momentum", {}).get("roc", []):
        n = int(w)
        out[f"roc_{n}"] = grp[price_field_used].transform(lambda s: s / s.shift(n) - 1)

    for w in cfg.get("volatility", {}).get("atr", []):
        n = int(w)
        atr_col = pd.Series(index=prices.index, dtype=float)
        for _, g in prices.groupby("ticker", sort=False):
            atr_col.loc[g.index] = compute_atr(g["high"], g["low"], g[price_field_used], n).to_numpy()
        out[f"atr_{n}"] = atr_col

    bb = cfg.get("volatility", {}).get("bbands", {"period": 20, "std": 2})
    bbn = int(bb.get("period", 20))
    bbs = float(bb.get("std", 2))
    bb_mid = grp[price_field_used].transform(lambda s: s.rolling(bbn, min_periods=bbn).mean())
    bb_std = grp[price_field_used].transform(lambda s: s.rolling(bbn, min_periods=bbn).std())
    out[f"bb_mid_{bbn}"] = bb_mid
    out[f"bb_upper_{bbn}_{int(bbs)}"] = bb_mid + bbs * bb_std
    out[f"bb_lower_{bbn}_{int(bbs)}"] = bb_mid - bbs * bb_std
    out[f"bb_bw_{bbn}_{int(bbs)}"] = (out[f"bb_upper_{bbn}_{int(bbs)}"] - out[f"bb_lower_{bbn}_{int(bbs)}"]) / bb_mid.replace(0, np.nan)
    out[f"bb_pctb_{bbn}_{int(bbs)}"] = (price - out[f"bb_lower_{bbn}_{int(bbs)}"]) / (
        out[f"bb_upper_{bbn}_{int(bbs)}"] - out[f"bb_lower_{bbn}_{int(bbs)}"]
    ).replace(0, np.nan)

    if cfg.get("volume", {}).get("obv", False):
        direction = grp[price_field_used].transform(lambda s: np.sign(s.diff()).fillna(0))
        out["obv"] = (direction * prices["volume"]).groupby(prices["ticker"], sort=False).cumsum()

    for w in cfg.get("volume", {}).get("mfi", []):
        n = int(w)
        tp = (prices["high"] + prices["low"] + prices[price_field_used]) / 3
        raw_mf = tp * prices["volume"]
        pos = raw_mf.where(tp > tp.groupby(prices["ticker"], sort=False).shift(1), 0.0)
        neg = raw_mf.where(tp < tp.groupby(prices["ticker"], sort=False).shift(1), 0.0)
        pos_sum = pos.groupby(prices["ticker"], sort=False).transform(lambda s: s.rolling(n, min_periods=n).sum())
        neg_sum = neg.groupby(prices["ticker"], sort=False).transform(lambda s: s.rolling(n, min_periods=n).sum())
        mfr = pos_sum / neg_sum.replace(0, np.nan)
        out[f"mfi_{n}"] = 100 - (100 / (1 + mfr))

    if not df_returns.empty:
        ret_cfg = cfg.get("return_derived", {})
        include = [int(x) for x in ret_cfg.get("include_upstream_returns", [])]
        merge_cols = ["ticker", "timestamp"]
        for h in include:
            col = f"ret_{h}"
            if col in df_returns.columns:
                merge_cols.append(col)
        merged = df_returns[merge_cols].copy() if len(merge_cols) > 2 else df_returns[["ticker", "timestamp"]].copy()
        out = out.merge(merged, on=["ticker", "timestamp"], how="left")

        for w in ret_cfg.get("rolling_vol", []):
            n = int(w)
            if "ret_1" in out.columns:
                out[f"rolling_vol_{n}"] = out.groupby("ticker", sort=False)["ret_1"].transform(
                    lambda s: s.rolling(n, min_periods=n).std()
                )

    return out.sort_values(["ticker", "timestamp"]).reset_index(drop=True)
