from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml
from rich import print

from ti_factory.crew.flow import FlowInput, TechnicalIndicatorsFlow
from ti_factory.io.loader import UpstreamLoader
from ti_factory.io.writer import FeatureWriter
from ti_factory.mcp.tools import MCPTools


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Technical Indicators Factory")
    sub = p.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="Run indicators pipeline")
    run.add_argument("--prices-ref", required=False, default="")
    run.add_argument("--returns-ref", required=False, default="")
    run.add_argument("--run-id", required=False, default="")
    run.add_argument("--out-root", required=False, default="./data/feature_store")
    run.add_argument("--reports-root", required=False, default="./reports")
    run.add_argument("--catalog", required=False, default="./configs/indicators_catalog.yaml")
    run.add_argument("--config", required=False, default="", help="Optional YAML file with the run args")

    return p


def _coalesce_args(args: argparse.Namespace) -> dict:
    if args.config:
        cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
        return cfg

    required = ["prices_ref", "returns_ref", "run_id"]
    payload = {
        "prices_ref": args.prices_ref,
        "returns_ref": args.returns_ref,
        "run_id": args.run_id,
        "out_root": args.out_root,
        "reports_root": args.reports_root,
        "catalog": args.catalog,
    }
    missing = [k for k in required if not payload.get(k)]
    if missing:
        raise ValueError(f"Missing required args: {missing}. Pass them directly or via --config.")
    return payload


def main() -> None:
    args = build_parser().parse_args()
    if args.command != "run":
        raise ValueError("Unsupported command")

    payload = _coalesce_args(args)
    tools = MCPTools(loader=UpstreamLoader(), writer=FeatureWriter())
    flow = TechnicalIndicatorsFlow(tools)

    out = flow.run(
        FlowInput(
            prices_ref=payload["prices_ref"],
            returns_ref=payload["returns_ref"],
            run_id=payload["run_id"],
            out_root=payload["out_root"],
            reports_root=payload["reports_root"],
            catalog_path=payload["catalog"],
        )
    )
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
