"""Load traces and kit scenarios into Step lists."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import Step, StepType

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SCENARIOS = ROOT / "data" / "scenarios.json"


def step_from_dict(raw: dict[str, Any]) -> Step:
    st = raw.get("type") or raw.get("step_type") or "execute"
    return Step(
        type=StepType(str(st).lower()),
        content=str(raw.get("content") or raw.get("message") or raw.get("text") or ""),
        risk=str(raw.get("risk", "normal")),
        failures=int(raw.get("failures", 0)),
        signals=list(raw.get("signals") or []),
        complexity=str(raw.get("complexity", "medium")),
        tokens_in=int(raw.get("tokens_in") or raw.get("input_tokens") or 0),
        tokens_out=int(raw.get("tokens_out") or raw.get("output_tokens") or 0),
        restricted_data=bool(raw.get("restricted_data", False)),
        success=raw.get("success"),
        meta=dict(raw.get("meta") or {}),
        id=raw.get("id"),
    )


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_scenarios(path: Path | None = None) -> list[dict[str, Any]]:
    p = path or DEFAULT_SCENARIOS
    raw = load_json(p)
    if isinstance(raw, dict) and "scenarios" in raw:
        return list(raw["scenarios"])
    if isinstance(raw, list):
        return raw
    raise ValueError(f"unsupported scenarios format in {p}")


def scenario_steps(scenario: dict[str, Any]) -> list[Step]:
    return [step_from_dict(s) for s in scenario.get("steps", [])]


def get_scenario(scenario_id: str, path: Path | None = None) -> dict[str, Any]:
    for sc in load_scenarios(path):
        if sc.get("id") == scenario_id:
            return sc
    raise KeyError(f"unknown scenario {scenario_id!r}")


def load_trace(path: Path) -> tuple[str, list[Step], dict[str, Any]]:
    """Load a trace file.

    Supported shapes:
    - kit scenarios.json (pick first scenario or all — caller handles)
    - { "id", "title?", "steps": [...] }
    - { "traces": [ { "id", "steps": [...] }, ... ] }  → first trace
    - [ { step }, ... ]
    """
    raw = load_json(path)
    meta: dict[str, Any] = {"source": str(path)}

    if isinstance(raw, list):
        return path.stem, [step_from_dict(s) for s in raw], meta

    if not isinstance(raw, dict):
        raise ValueError(f"unsupported trace JSON in {path}")

    if "scenarios" in raw:
        sc = raw["scenarios"][0]
        return str(sc.get("id", path.stem)), scenario_steps(sc), {**meta, "title": sc.get("title")}

    if "traces" in raw:
        tr = raw["traces"][0]
        return str(tr.get("id", path.stem)), [step_from_dict(s) for s in tr["steps"]], meta

    if "steps" in raw:
        return str(raw.get("id", path.stem)), [step_from_dict(s) for s in raw["steps"]], {
            **meta,
            "title": raw.get("title"),
        }

    raise ValueError(f"no steps found in {path}")


def list_scenario_ids(path: Path | None = None) -> list[str]:
    return [str(s["id"]) for s in load_scenarios(path)]
