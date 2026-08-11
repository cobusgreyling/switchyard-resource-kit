"""Backward-compatible re-exports from switchyard_ops. """

from __future__ import annotations

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from switchyard_ops import (  # noqa: E402, F401
    EscalationRouter,
    LlmClassifierRouter,
    RandomRouter,
    RouteDecision,
    SimpleSwitchyard,
    StageRouter,
    Step,
    StepType,
    Target,
    estimate_cost,
    summarize_run,
)
from switchyard_ops.loaders import get_scenario, load_scenarios, scenario_steps  # noqa: E402, F401

__all__ = [
    "EscalationRouter",
    "LlmClassifierRouter",
    "RandomRouter",
    "RouteDecision",
    "SimpleSwitchyard",
    "StageRouter",
    "Step",
    "StepType",
    "Target",
    "estimate_cost",
    "get_scenario",
    "load_scenarios",
    "scenario_steps",
    "summarize_run",
]
