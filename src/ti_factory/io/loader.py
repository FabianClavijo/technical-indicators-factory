from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Tuple

import pandas as pd


class UpstreamLoader:
    def load_feature_store_ref(self, ref: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        root = Path(ref)
        data_candidates = [root / "data.parquet", root / "data_returns.parquet", root / "features.parquet"]
        meta_candidates = [root / "metadata.json", root / "metadata_returns.json"]
        data_path = next((p for p in data_candidates if p.exists()), None)
        meta_path = next((p for p in meta_candidates if p.exists()), None)
        if data_path is None:
            raise FileNotFoundError(f"No parquet found under {root}; tried {[str(p) for p in data_candidates]}")
        if meta_path is None:
            raise FileNotFoundError(f"No metadata found under {root}; tried {[str(p) for p in meta_candidates]}")

        df = pd.read_parquet(data_path)
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        return df, meta

    def load_optional_json(self, path: str) -> Dict[str, Any]:
        p = Path(path)
        if not p.exists():
            return {}
        return json.loads(p.read_text(encoding="utf-8"))
