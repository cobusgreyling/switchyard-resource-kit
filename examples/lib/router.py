"""Educational routers mirroring NVIDIA Switchyard strategies.

These are offline-friendly stand-ins so you can learn routing policy without
compiling the Rust server. Wire real Switchyard via configs/ + switchyard-server
when ready (see README).
"""

from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass, field

from .models import RouteDecision, Step, StepType, Target


DEFAULT_TARGETS = {
    "strong": Target("strong", "openai/gpt-4o", "strong", 3.0, 15.0),
    "weak": Target("weak", "openai/gpt-4o-mini", "weak", 0.15, 0.6),
    "lightning": Target("lightning", "nvidia/nemotron-3.5-lightning", "lightning", 0.2, 0.6),
    "local": Target("local", "local/vllm", "local", 0.0, 0.0),
}


def _pick(targets: dict[str, Target], name: str) -> Target:
    if name not in targets:
        raise KeyError(f"unknown target {name!r}; have {list(targets)}")
    return targets[name]


@dataclass
class SimpleSwitchyard:
    """Plan / execute / verify policy (agent harness style).

    Maps cleanly to how teams use Switchyard with Nemotron Lightning:
    plan & hard verify on strong; volume execute on lightning.
    """

    strong: str = "strong"
    weak: str = "lightning"
    local: str = "local"
    failure_escalate_after: int = 2
    targets: dict[str, Target] = field(default_factory=lambda: dict(DEFAULT_TARGETS))
    history: list[RouteDecision] = field(default_factory=list)

    def route(self, step: Step) -> RouteDecision:
        if step.restricted_data:
            t = _pick(self.targets, self.local)
            d = RouteDecision(t.name, t.model_id, "privacy: restricted → local", "policy")
        elif step.failures >= self.failure_escalate_after:
            t = _pick(self.targets, self.strong)
            d = RouteDecision(
                t.name, t.model_id, f"escalate after {step.failures} failures", "policy"
            )
        elif step.type in {StepType.PLAN, StepType.ESCALATE}:
            t = _pick(self.targets, self.strong)
            d = RouteDecision(t.name, t.model_id, "planning needs strong tier", "policy")
        elif step.risk == "high" and step.type == StepType.VERIFY:
            t = _pick(self.targets, self.strong)
            d = RouteDecision(t.name, t.model_id, "high-risk verification", "policy")
        else:
            t = _pick(self.targets, self.weak)
            d = RouteDecision(t.name, t.model_id, "default high-volume execute", "policy")
        self.history.append(d)
        return d


@dataclass
class StageRouter:
    """Signal-driven stage router (Switchyard stage_router analogue).

    Uses tool results, errors, and step type — no extra classifier call for
    most turns. Falls back to strong on error / escalate signals.
    """

    efficient: str = "lightning"
    capable: str = "strong"
    targets: dict[str, Target] = field(default_factory=lambda: dict(DEFAULT_TARGETS))
    history: list[RouteDecision] = field(default_factory=list)

    ERROR_SIGNALS = frozenset({"error", "test_fail", "retry", "timeout", "rate_limit"})
    CAPABLE_SIGNALS = frozenset({"policy_check", "security_review", "architecture"})

    def route(self, step: Step) -> RouteDecision:
        sigs = set(step.signals)
        if step.type in {StepType.PLAN, StepType.ESCALATE}:
            t = _pick(self.targets, self.capable)
            d = RouteDecision(t.name, t.model_id, "stage: plan/escalate → capable", "stage_router")
        elif sigs & self.ERROR_SIGNALS or step.failures >= 1:
            t = _pick(self.targets, self.capable)
            d = RouteDecision(
                t.name, t.model_id, f"stage: error signals {sorted(sigs & self.ERROR_SIGNALS) or 'failures'}", "stage_router"
            )
        elif sigs & self.CAPABLE_SIGNALS or (step.risk == "high" and step.type == StepType.VERIFY):
            t = _pick(self.targets, self.capable)
            d = RouteDecision(t.name, t.model_id, "stage: high-stakes verify signals", "stage_router")
        else:
            t = _pick(self.targets, self.efficient)
            d = RouteDecision(t.name, t.model_id, "stage: tool/progress → efficient", "stage_router")
        self.history.append(d)
        return d


@dataclass
class LlmClassifierRouter:
    """Content-based weak/strong classifier (llm_classifier analogue).

    Offline: heuristic score from complexity keywords + length.
    Online: swap `score_fn` to call a real judge model.
    """

    weak: str = "weak"
    strong: str = "strong"
    base_threshold: float = 0.5
    targets: dict[str, Target] = field(default_factory=lambda: dict(DEFAULT_TARGETS))
    history: list[RouteDecision] = field(default_factory=list)

    HARD_MARKERS = (
        "architecture",
        "multi-region",
        "race",
        "security",
        "prove",
        "design",
        "refactor",
        "diagnose",
        "decompose",
        "outline",
        "cross-check",
        "active-active",
    )

    def score(self, step: Step) -> float:
        if step.complexity == "high":
            return 0.9
        if step.complexity == "low":
            return 0.15
        text = step.content.lower()
        hits = sum(1 for m in self.HARD_MARKERS if m in text)
        length_boost = min(len(text) / 400.0, 0.25)
        type_boost = 0.35 if step.type in {StepType.PLAN, StepType.ESCALATE} else 0.0
        risk_boost = 0.25 if step.risk == "high" else 0.0
        return min(1.0, 0.2 + hits * 0.18 + length_boost + type_boost + risk_boost)

    def route(self, step: Step) -> RouteDecision:
        s = self.score(step)
        if s >= self.base_threshold:
            t = _pick(self.targets, self.strong)
            d = RouteDecision(
                t.name, t.model_id, f"classifier: score {s:.2f} ≥ {self.base_threshold}", "llm_classifier", s
            )
        else:
            t = _pick(self.targets, self.weak)
            d = RouteDecision(
                t.name, t.model_id, f"classifier: score {s:.2f} < {self.base_threshold}", "llm_classifier", s
            )
        self.history.append(d)
        return d


@dataclass
class EscalationRouter:
    """Weak-first + judge escalation (escalation mode analogue).

    Simulates: try efficient tier, then escalate if judge says answer is weak
    or step already has failures.
    """

    weak: str = "lightning"
    strong: str = "strong"
    targets: dict[str, Target] = field(default_factory=lambda: dict(DEFAULT_TARGETS))
    history: list[RouteDecision] = field(default_factory=list)

    def judge_needs_strong(self, step: Step) -> bool:
        if step.failures >= 1:
            return True
        if step.type in {StepType.PLAN, StepType.ESCALATE}:
            return True
        if step.risk == "high":
            return True
        if step.complexity == "high":
            return True
        text = step.content.lower()
        return any(k in text for k in ("race", "architecture", "security", "policy"))

    def route(self, step: Step) -> RouteDecision:
        # First hop always weak in pure escalation; we collapse to one decision
        # for the offline demo and note whether judge would escalate.
        if self.judge_needs_strong(step):
            t = _pick(self.targets, self.strong)
            d = RouteDecision(
                t.name, t.model_id, "escalation: judge escalated weak → strong", "escalation"
            )
        else:
            t = _pick(self.targets, self.weak)
            d = RouteDecision(
                t.name, t.model_id, "escalation: weak tier accepted", "escalation"
            )
        self.history.append(d)
        return d


@dataclass
class RandomRouter:
    """Weighted random split for A/B and cost baselines."""

    weights: dict[str, float] = field(default_factory=lambda: {"strong": 0.3, "weak": 0.7})
    seed: int | None = 42
    targets: dict[str, Target] = field(default_factory=lambda: dict(DEFAULT_TARGETS))
    history: list[RouteDecision] = field(default_factory=list)

    def __post_init__(self) -> None:
        self._rng = random.Random(self.seed)

    def route(self, step: Step) -> RouteDecision:
        names = list(self.weights)
        w = [self.weights[n] for n in names]
        # Deterministic per content if seed set: stable demos
        if self.seed is not None:
            h = int(hashlib.sha256(step.content.encode()).hexdigest()[:8], 16)
            self._rng.seed(self.seed + h)
        choice = self._rng.choices(names, weights=w, k=1)[0]
        t = _pick(self.targets, choice)
        d = RouteDecision(
            t.name, t.model_id, f"random: weights={self.weights}", "random"
        )
        self.history.append(d)
        return d
