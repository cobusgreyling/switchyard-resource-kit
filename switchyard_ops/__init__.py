"""switchyard-ops — routing-aware ops layer on top of NVIDIA NeMo Switchyard.

Simulate multi-model strategies on traces, report tokenomics, emit routes.toml
for the official switchyard-server. Educational routers approximate upstream
algorithms offline; production traffic still goes through NVIDIA Switchyard.
"""

from __future__ import annotations

__version__ = "0.2.0"

from .metrics import estimate_cost, summarize_run
from .models import RouteDecision, Step, StepType, Target
from .routers import (
    STRATEGY_NAMES,
    EscalationRouter,
    LlmClassifierRouter,
    RandomRouter,
    SimpleSwitchyard,
    StageRouter,
    make_router,
)

__all__ = [
    "EscalationRouter",
    "LlmClassifierRouter",
    "RandomRouter",
    "RouteDecision",
    "STRATEGY_NAMES",
    "SimpleSwitchyard",
    "StageRouter",
    "Step",
    "StepType",
    "Target",
    "estimate_cost",
    "make_router",
    "summarize_run",
    "__version__",
]
