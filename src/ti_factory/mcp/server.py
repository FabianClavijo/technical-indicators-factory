from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from fastmcp import FastMCP

from ti_factory.features.registry import load_catalog
from ti_factory.io.loader import UpstreamLoader
from ti_factory.io.writer import FeatureWriter
from ti_factory.mcp.tools import MCPTools

mcp = FastMCP("technical-indicators-mcp")
_tools = MCPTools(loader=UpstreamLoader(), writer=FeatureWriter())


@mcp.tool
def load_prices(prices_ref: str) -> Dict[str, Any]:
    res = _tools.load_prices(prices_ref)
    return {"rows": int(len(res["df"])), "columns": list(res["df"].columns), "meta": res["meta"]}


@mcp.tool
def load_returns(returns_ref: str) -> Dict[str, Any]:
    res = _tools.load_returns(returns_ref)
    return {"rows": int(len(res["df"])), "columns": list(res["df"].columns), "meta": res["meta"]}


@mcp.tool
def validate_contract(prices_ref: str) -> Dict[str, Any]:
    res = _tools.load_prices(prices_ref)
    return _tools.validate_contract(res["df"], res["meta"])


@mcp.tool
def compute_indicators(prices_ref: str, returns_ref: str, catalog_path: str) -> Dict[str, Any]:
    prices = _tools.load_prices(prices_ref)
    rets = _tools.load_returns(returns_ref)
    contract = _tools.validate_contract(prices["df"], prices["meta"])
    cat = load_catalog(catalog_path)
    df = _tools.compute_indicators(prices["df"], rets["df"], cat, contract["price_field_used"])
    return {"rows": int(len(df)), "columns": list(df.columns)}


if __name__ == "__main__":
    mcp.run()
