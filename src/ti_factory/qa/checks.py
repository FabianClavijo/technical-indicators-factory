from __future__ import annotations

from typing import Any, Dict

import numpy as np
import pandas as pd


def run_checks(df_features: pd.DataFrame, df_prices: pd.DataFrame) -> Dict[str, Any]:
    report: Dict[str, Any] = {
        "ok": True,
        "issues": [],
        "row_count": int(len(df_features)),
        "missingness": {},
        "warmup_missingness": {},
        "unexpected_missingness": {},
        "coverage": {},
    }

    if df_features.empty:
        report["ok"] = False
        report["issues"].append("empty_features")
        return report

    if df_features[["ticker", "timestamp"]].duplicated().any():
        report["ok"] = False
        report["issues"].append("duplicate_(ticker,timestamp)")

    for ticker, group in df_features.groupby("ticker", sort=False):
        ts = pd.to_datetime(group["timestamp"], utc=True)
        if not ts.is_monotonic_increasing:
            report["ok"] = False
            report["issues"].append(f"non_monotonic_timestamp:{ticker}")
            break

    numeric_cols = [c for c in df_features.columns if c not in {"ticker", "timestamp"}]
    for col in numeric_cols:
        miss = float(df_features[col].isna().mean())
        report["missingness"][col] = miss
        warmup = float(df_features.groupby("ticker", sort=False)[col].apply(lambda s: _leading_nan_ratio(s)).mean())
        report["warmup_missingness"][col] = warmup
        report["unexpected_missingness"][col] = max(0.0, miss - warmup)

    inf_cols = [c for c in numeric_cols if np.isinf(df_features[c].to_numpy(dtype=float, copy=False)).any()]
    if inf_cols:
        report["ok"] = False
        report["issues"].append(f"inf_values:{','.join(inf_cols)}")

    expected_tickers = set(df_prices["ticker"].astype(str).unique().tolist())
    got_tickers = set(df_features["ticker"].astype(str).unique().tolist())
    missing_tickers = sorted(expected_tickers - got_tickers)
    report["coverage"] = {
        "expected_tickers": len(expected_tickers),
        "output_tickers": len(got_tickers),
        "missing_tickers": missing_tickers,
    }
    if missing_tickers:
        report["ok"] = False
        report["issues"].append(f"missing_tickers:{','.join(missing_tickers)}")

    # basic leakage heuristic: perfect correlation with next-day return is suspicious
    if "ret_1" in df_features.columns:
        lead = df_features.groupby("ticker", sort=False)["ret_1"].shift(-1)
        suspicious = []
        for col in numeric_cols:
            if col == "ret_1":
                continue
            corr = df_features[col].corr(lead)
            if corr is not None and np.isfinite(corr) and abs(corr) > 0.999:
                suspicious.append(col)
        if suspicious:
            report["issues"].append(f"suspicious_future_corr:{','.join(suspicious)}")

    return report


def _leading_nan_ratio(series: pd.Series) -> float:
    n = len(series)
    if n == 0:
        return 0.0
    mask = series.isna().to_numpy()
    lead = 0
    for flag in mask:
        if flag:
            lead += 1
        else:
            break
    return lead / n
