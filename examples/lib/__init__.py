"""Educational Switchyard-shaped routing library for offline demos."""

from .metrics import estimate_cost, summarize_run
from .models import RouteDecision, Step, StepType, Target
from .router import (
    EscalationRouter,
    LlmClassifierRouter,
    RandomRouter,
    SimpleSwitchyard,
    StageRouter,
)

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
    "summarize_run",
]
