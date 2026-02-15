from __future__ import annotations

from typing import Any, Dict, List

from pydantic import BaseModel


class ContractReport(BaseModel):
    ok: bool
    issues: List[str]
    price_field_used: str


class WritePaths(BaseModel):
    dataset_ref: str
    metadata_path: str
    qa_json: str
    qa_md: str
    run_summary: str


class ToolLog(BaseModel):
    tool: str
    payload: Dict[str, Any]
