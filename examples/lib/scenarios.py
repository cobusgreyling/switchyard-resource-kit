"""Load demo scenarios from data/scenarios.json."""

from __future__ import annotations

import json
from pathlib import Path

from .models import Step, StepType

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "scenarios.json"


def load_scenarios(path: Path | None = None) -> list[dict]:
    p = path or DATA
    raw = json.loads(p.read_text(encoding="utf-8"))
    return list(raw["scenarios"])


def scenario_steps(scenario: dict) -> list[Step]:
    out: list[Step] = []
    for s in scenario["steps"]:
        out.append(
            Step(
                type=StepType(s["type"]),
                content=s["content"],
                risk=s.get("risk", "normal"),
                failures=int(s.get("failures", 0)),
                signals=list(s.get("signals", [])),
                complexity=s.get("complexity", "medium"),
                tokens_in=int(s.get("tokens_in", 0)),
                tokens_out=int(s.get("tokens_out", 0)),
                restricted_data=bool(s.get("restricted_data", False)),
            )
        )
    return out


def get_scenario(scenario_id: str) -> dict:
    for sc in load_scenarios():
        if sc["id"] == scenario_id:
            return sc
    raise KeyError(f"unknown scenario {scenario_id!r}")
