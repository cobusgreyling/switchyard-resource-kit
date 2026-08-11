"""Human-readable and machine reports from simulation results."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def report_markdown(result: dict[str, Any]) -> str:
    lines: list[str] = []
    title = (result.get("meta") or {}).get("title") or result.get("id") or "run"
    lines.append(f"# switchyard-ops report — {title}")
    lines.append("")
    mode = result.get("mode", "simulate")

    if mode == "compare" or "rows" in result:
        lines.append("## Strategy comparison")
        lines.append("")
        lines.append("| Strategy | Routed $ | Frontier $ | Save % | Tiers |")
        lines.append("|----------|---------:|-----------:|-------:|-------|")
        for row in result.get("rows", []):
            tiers = ", ".join(f"{k}:{v}" for k, v in (row.get("tier_counts") or {}).items())
            lines.append(
                f"| {row['strategy']} | {row['routed_cost_usd']:.4f} | "
                f"{row['frontier_only_usd']:.4f} | {row['savings_pct']} | {tiers} |"
            )
        lines.append("")
        if result.get("recommendation"):
            lines.append(f"**Recommendation:** `{result['recommendation']}`")
            lines.append("")
            lines.append(result.get("recommendation_reason") or "")
            lines.append("")
            lines.append("Next: emit a deployable config:")
            lines.append("")
            lines.append("```bash")
            lines.append(f"switchyard-ops emit-toml --strategy {result['recommendation']} -o routes.toml")
            lines.append("switchyard-server --config routes.toml --dry-run")
            lines.append("```")
        return "\n".join(lines) + "\n"

    report = result.get("report") or {}
    strategy = result.get("strategy", "?")
    lines.append(f"**Strategy:** `{strategy}`")
    lines.append("")
    lines.append("## Tokenomics")
    lines.append("")
    lines.append(f"| Metric | Value |")
    lines.append(f"|--------|------:|")
    lines.append(f"| Steps | {report.get('steps', '—')} |")
    lines.append(f"| Routed $ | {report.get('routed_cost_usd', 0):.4f} |")
    lines.append(f"| Frontier-only $ | {report.get('frontier_only_usd', 0):.4f} |")
    lines.append(f"| Savings $ | {report.get('savings_usd', 0):.4f} |")
    lines.append(f"| Savings % | {report.get('savings_pct', 0)} |")
    if report.get("success_rate") is not None:
        lines.append(f"| Success rate | {report['success_rate']:.0%} |")
    lines.append("")
    lines.append("## Step routing")
    lines.append("")
    lines.append("| # | Type | Target | Reason |")
    lines.append("|---|------|--------|--------|")
    for i, s in enumerate(result.get("steps") or [], 1):
        reason = (s.get("reason") or "").replace("|", "\\|")
        lines.append(f"| {i} | {s.get('type')} | {s.get('target')} | {reason} |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(
        "Educational simulation — production traffic should use "
        "[NVIDIA-NeMo/Switchyard](https://github.com/NVIDIA-NeMo/Switchyard)."
    )
    lines.append("")
    return "\n".join(lines)


def report_json(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=2) + "\n"


def write_report(result: dict[str, Any], path: Path, fmt: str = "md") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "json":
        path.write_text(report_json(result), encoding="utf-8")
    else:
        path.write_text(report_markdown(result), encoding="utf-8")
