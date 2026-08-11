"""Unit tests for educational routers — no network."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from switchyard_ops.metrics import estimate_cost, summarize_run
from switchyard_ops.models import Step, StepType
from switchyard_ops.routers import (
    EscalationRouter,
    LlmClassifierRouter,
    RandomRouter,
    SimpleSwitchyard,
    StageRouter,
)
from switchyard_ops.loaders import load_scenarios, scenario_steps


def test_policy_routes_plan_to_strong():
    r = SimpleSwitchyard()
    d = r.route(Step(StepType.PLAN, "decompose task"))
    assert d.target == "strong"


def test_policy_routes_execute_to_lightning():
    r = SimpleSwitchyard()
    d = r.route(Step(StepType.EXECUTE, "call tool"))
    assert d.target == "lightning"


def test_policy_escalates_after_failures():
    r = SimpleSwitchyard(failure_escalate_after=2)
    d = r.route(Step(StepType.EXECUTE, "retry", failures=2))
    assert d.target == "strong"


def test_stage_router_errors_to_capable():
    r = StageRouter()
    d = r.route(Step(StepType.EXECUTE, "run tests", signals=["error", "test_fail"]))
    assert d.target == "strong"


def test_stage_router_tools_to_efficient():
    r = StageRouter()
    d = r.route(Step(StepType.EXECUTE, "grep files", signals=["tool_result"]))
    assert d.target == "lightning"


def test_classifier_threshold():
    r = LlmClassifierRouter(base_threshold=0.5)
    easy = r.route(Step(StepType.EXECUTE, "hi", complexity="low"))
    hard = r.route(Step(StepType.EXECUTE, "design multi-region architecture", complexity="high"))
    assert easy.target == "weak"
    assert hard.target == "strong"
    assert hard.score is not None and hard.score >= 0.5


def test_escalation_on_risk():
    r = EscalationRouter()
    d = r.route(Step(StepType.VERIFY, "policy", risk="high"))
    assert d.target == "strong"


def test_random_deterministic_with_seed():
    a = RandomRouter(seed=7)
    b = RandomRouter(seed=7)
    step = Step(StepType.EXECUTE, "same content always")
    assert a.route(step).target == b.route(step).target


def test_scenarios_load_and_summarize():
    scenarios = load_scenarios()
    assert len(scenarios) >= 3
    sc = scenarios[0]
    steps = scenario_steps(sc)
    router = StageRouter()
    decisions = [router.route(s) for s in steps]
    report = summarize_run(steps, decisions)
    assert report["steps"] == len(steps)
    assert report["frontier_only_usd"] >= report["routed_cost_usd"]
    assert "savings_pct" in report


def test_estimate_cost_zero_tokens():
    assert estimate_cost([])["total_usd"] == 0.0
