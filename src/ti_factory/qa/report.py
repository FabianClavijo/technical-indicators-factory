from __future__ import annotations

from typing import Any, Dict


def qa_to_markdown(report: Dict[str, Any]) -> str:
    lines = [f"# QA Report\n", f"- ok: {report.get('ok')}\n", f"- row_count: {report.get('row_count')}\n"]
    issues = report.get("issues", [])
    lines.append(f"- issues: {issues}\n")
    lines.append("\n## Coverage\n")
    cov = report.get("coverage", {})
    lines.append(f"- expected_tickers: {cov.get('expected_tickers')}\n")
    lines.append(f"- output_tickers: {cov.get('output_tickers')}\n")
    lines.append(f"- missing_tickers: {cov.get('missing_tickers')}\n")
    lines.append("\n## Missingness\n")
    for col, miss in sorted(report.get("missingness", {}).items()):
        warm = report.get("warmup_missingness", {}).get(col, 0.0)
        unexp = report.get("unexpected_missingness", {}).get(col, 0.0)
        lines.append(f"- {col}: missing={miss:.4f}, warmup={warm:.4f}, unexpected={unexp:.4f}\n")
    return "".join(lines)
