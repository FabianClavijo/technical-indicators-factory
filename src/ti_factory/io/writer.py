from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

import pandas as pd


class FeatureWriter:
    def write_dataset(
        self,
        out_root: str,
        run_id: str,
        universe_hash: str,
        freq: str,
        df: pd.DataFrame,
        metadata: Dict[str, Any],
    ) -> str:
        out_dir = (
            Path(out_root)
            / "dataset_type=technical_indicators"
            / f"frequency={freq}"
            / f"run_id={run_id}"
            / f"universe_hash={universe_hash}"
        )
        out_dir.mkdir(parents=True, exist_ok=True)
        df.to_parquet(out_dir / "data.parquet", index=False)
        (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        return str(out_dir)

    def write_reports(self, reports_root: str, run_id: str, qa_json: Dict[str, Any], qa_md: str, run_summary: Dict[str, Any]) -> Dict[str, str]:
        out_dir = Path(reports_root) / f"run_{run_id}"
        out_dir.mkdir(parents=True, exist_ok=True)

        qa_json_path = out_dir / "qa_report.json"
        qa_md_path = out_dir / "qa_report.md"
        run_summary_path = out_dir / "run_summary.json"

        qa_json_path.write_text(json.dumps(qa_json, indent=2), encoding="utf-8")
        qa_md_path.write_text(qa_md, encoding="utf-8")
        run_summary_path.write_text(json.dumps(run_summary, indent=2), encoding="utf-8")

        return {
            "qa_json": str(qa_json_path),
            "qa_md": str(qa_md_path),
            "run_summary": str(run_summary_path),
        }
