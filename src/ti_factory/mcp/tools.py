from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict

import pandas as pd

from ti_factory.features.compute import compute_indicators
from ti_factory.features.registry import IndicatorCatalog
from ti_factory.io.lineage import hash_schema
from ti_factory.io.loader import UpstreamLoader
from ti_factory.io.writer import FeatureWriter
from ti_factory.qa.checks import run_checks
from ti_factory.qa.report import qa_to_markdown


@dataclass
class MCPTools:
    loader: UpstreamLoader
    writer: FeatureWriter

    def load_prices(self, prices_ref: str) -> Dict[str, Any]:
        df, meta = self.loader.load_feature_store_ref(prices_ref)
        return {"df": df, "meta": meta}

    def load_returns(self, returns_ref: str) -> Dict[str, Any]:
        df, meta = self.loader.load_feature_store_ref(returns_ref)
        return {"df": df, "meta": meta}

    def validate_contract(self, df: pd.DataFrame, meta: Dict[str, Any]) -> Dict[str, Any]:
        issues = []
        for col in ["ticker", "timestamp", "close"]:
            if col not in df.columns:
                issues.append(f"missing_required_col:{col}")
        price_field_used = "adj_close" if "adj_close" in df.columns and df["adj_close"].notna().any() else "close"
        return {"ok": len(issues) == 0, "issues": issues, "price_field_used": price_field_used, "meta": meta}

    def compute_indicators(self, df_prices: pd.DataFrame, df_returns: pd.DataFrame, catalog: IndicatorCatalog, price_field_used: str) -> pd.DataFrame:
        return compute_indicators(df_prices=df_prices, df_returns=df_returns, catalog=catalog, price_field_used=price_field_used)

    def run_qa(self, df_features: pd.DataFrame, df_prices: pd.DataFrame) -> Dict[str, Any]:
        qa_json = run_checks(df_features=df_features, df_prices=df_prices)
        qa_md = qa_to_markdown(qa_json)
        return {"qa_json": qa_json, "qa_md": qa_md}

    def write_feature_store(self, df_features: pd.DataFrame, out_root: str, metadata: Dict[str, Any]) -> str:
        return self.writer.write_dataset(
            out_root=out_root,
            run_id=metadata["run_id"],
            universe_hash=metadata["universe_hash"],
            freq=metadata.get("freq", "1d"),
            df=df_features,
            metadata=metadata,
        )

    def write_reports(self, reports_root: str, run_id: str, qa: Dict[str, Any], run_summary: Dict[str, Any]) -> Dict[str, str]:
        return self.writer.write_reports(reports_root=reports_root, run_id=run_id, qa_json=qa["qa_json"], qa_md=qa["qa_md"], run_summary=run_summary)

    def hash_schema(self, df: pd.DataFrame) -> str:
        return hash_schema(df)


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
