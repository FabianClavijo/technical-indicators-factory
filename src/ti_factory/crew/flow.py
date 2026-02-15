from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

from ti_factory.crew.agents import build_agents
from ti_factory.crew.tasks import build_tasks
from ti_factory.features.registry import load_catalog
from ti_factory.io.lineage import hash_dict, infer_upstream_run_summary
from ti_factory.mcp.tools import MCPTools, utc_now


@dataclass
class FlowInput:
    prices_ref: str
    returns_ref: str
    run_id: str
    out_root: str
    reports_root: str
    catalog_path: str


class TechnicalIndicatorsFlow:
    def __init__(self, tools: MCPTools):
        self.tools = tools
        self.agents = build_agents()
        self.tasks = build_tasks()

    def run(self, params: FlowInput) -> Dict[str, Any]:
        prices = self.tools.load_prices(params.prices_ref)
        returns = self.tools.load_returns(params.returns_ref)
        contract = self.tools.validate_contract(prices["df"], prices["meta"])
        if not contract["ok"]:
            raise ValueError(f"Data contract failed: {contract['issues']}")

        catalog = load_catalog(params.catalog_path)
        feats = self.tools.compute_indicators(prices["df"], returns["df"], catalog, contract["price_field_used"])
        qa = self.tools.run_qa(feats, prices["df"])

        universe_hash = str(prices["meta"].get("universe_hash", "unknown"))
        freq = str(prices["meta"].get("freq", "1d"))

        upstream_summary_path = infer_upstream_run_summary(params.prices_ref)
        upstream_summary = {}
        if upstream_summary_path and upstream_summary_path.exists():
            upstream_summary = self.tools.loader.load_optional_json(str(upstream_summary_path))

        metadata = {
            "dataset_type": "technical_indicators",
            "run_id": params.run_id,
            "universe_hash": universe_hash,
            "freq": freq,
            "timezone": str(prices["meta"].get("timezone", "UTC")),
            "created_at": utc_now(),
            "upstream": {
                "prices_ref": params.prices_ref,
                "returns_ref": params.returns_ref,
                "prices_schema_hash": prices["meta"].get("schema_hash"),
                "returns_schema_hash": returns["meta"].get("schema_hash"),
                "qa_ref": str(upstream_summary.get("qa_json", "")),
                "upstream_run_summary": str(upstream_summary_path) if upstream_summary_path else "",
            },
            "price_field_used": contract["price_field_used"],
            "indicator_catalog": {
                "version": catalog.version,
                "items": catalog.payload,
            },
            "schema_hash": self.tools.hash_schema(feats),
        }

        dataset_ref = self.tools.write_feature_store(feats, params.out_root, metadata)
        run_summary = {
            "run_id": params.run_id,
            "dataset_ref": dataset_ref,
            "qa_ok": qa["qa_json"].get("ok", False),
            "issues": qa["qa_json"].get("issues", []),
            "lineage_hash": hash_dict({"metadata": metadata, "qa": qa["qa_json"]}),
        }
        report_paths = self.tools.write_reports(params.reports_root, params.run_id, qa, run_summary)

        return {
            "run_id": params.run_id,
            "dataset_ref": dataset_ref,
            "metadata_path": str(Path(dataset_ref) / "metadata.json"),
            **report_paths,
            "failed_tickers": qa["qa_json"].get("coverage", {}).get("missing_tickers", []),
        }
