from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict

import pandas as pd


def hash_schema(df: pd.DataFrame) -> str:
    schema = [{"name": c, "dtype": str(df[c].dtype)} for c in df.columns]
    payload = json.dumps(schema, separators=(",", ":"), sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def hash_dict(payload: Dict[str, Any]) -> str:
    encoded = json.dumps(payload, separators=(",", ":"), sort_keys=True)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def infer_upstream_run_summary(prices_ref: str) -> Path:
    ref = Path(prices_ref)
    parts = ref.parts
    run_id = ""
    for p in parts:
        if p.startswith("run_id="):
            run_id = p.split("=", 1)[1]
            break
    if not run_id:
        return Path()

    # sibling repo convention from historical-prices-returns-factory
    # .../historical-prices-returns-factory/data/feature_store/...
    # -> .../historical-prices-returns-factory/reports/<run_id>/run_summary.json
    repo_root = None
    for i, p in enumerate(parts):
        if p == "data" and i > 0:
            repo_root = Path(*parts[:i])
            break
    if repo_root is None:
        return Path()
    return repo_root / "reports" / run_id / "run_summary.json"
