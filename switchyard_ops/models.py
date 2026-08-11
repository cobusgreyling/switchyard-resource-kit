"""Shared types for routing simulation."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class StepType(str, Enum):
    PLAN = "plan"
    EXECUTE = "execute"
    VERIFY = "verify"
    ESCALATE = "escalate"


@dataclass
class Target:
    """A named backend role (maps to Switchyard targets)."""

    name: str
    model_id: str
    tier: str  # strong | weak | lightning | local
    cost_in: float = 0.0
    cost_out: float = 0.0


@dataclass
class Step:
    type: StepType
    content: str
    risk: str = "normal"
    failures: int = 0
    signals: list[str] = field(default_factory=list)
    complexity: str = "medium"  # low | medium | high
    tokens_in: int = 0
    tokens_out: int = 0
    restricted_data: bool = False
    success: bool | None = None
    meta: dict[str, Any] = field(default_factory=dict)
    id: str | None = None


@dataclass
class RouteDecision:
    target: str
    model_id: str
    reason: str
    strategy: str
    score: float | None = None
