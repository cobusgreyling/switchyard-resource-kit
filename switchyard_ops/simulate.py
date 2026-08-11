"""Replay traces under one or more routing strategies."""

from __future__ import annotations

from typing import Any

from .loaders import get_scenario, load_scenarios, load_trace, scenario_steps
from .metrics import summarize_run
from .models import Step
from .routers import STRATEGY_NAMES, make_router
from pathlib import Path


def simulate_steps(steps: list[Step], strategy: str, **router_kwargs) -> dict[str, Any]:
    router = make_router(strategy, **router_kwargs)
    decisions = [router.route(s) for s in steps]
    report = summarize_run(steps, decisions)
    return {
        "strategy": strategy,
        "steps": [
            {
                "id": s.id,
                "type": s.type.value,
                "content": s.content,
                "signals": s.signals,
                "risk": s.risk,
                "failures": s.failures,
                "tokens_in": s.tokens_in,
                "tokens_out": s.tokens_out,
                "target": d.target,
                "model_id": d.model_id,
                "reason": d.reason,
                "score": d.score,
            }
            for s, d in zip(steps, decisions)
        ],
        "report": report,
    }


def simulate_scenario(
    scenario_id: str,
    strategy: str = "stage",
    scenarios_path: Path | None = None,
    **router_kwargs,
) -> dict[str, Any]:
    sc = get_scenario(scenario_id, scenarios_path)
    steps = scenario_steps(sc)
    out = simulate_steps(steps, strategy, **router_kwargs)
    out["scenario"] = {
        "id": sc.get("id"),
        "title": sc.get("title"),
        "description": sc.get("description"),
    }
    return out


# Random is useful for A/B baselines but is not a quality-aware deploy default.
_RECOMMEND_EXCLUDE = frozenset({"random", "frontier_only"})


def compare_strategies(
    steps: list[Step],
    strategies: list[str] | None = None,
    **router_kwargs,
) -> dict[str, Any]:
    names = strategies or [s for s in STRATEGY_NAMES if s != "frontier_only"]
    rows = []
    for name in names:
        sim = simulate_steps(steps, name, **router_kwargs)
        r = sim["report"]
        strong_n = int((r.get("tier_counts") or {}).get("strong", 0))
        rows.append(
            {
                "strategy": name,
                "routed_cost_usd": r["routed_cost_usd"],
                "frontier_only_usd": r["frontier_only_usd"],
                "savings_usd": r["savings_usd"],
                "savings_pct": r["savings_pct"],
                "tier_counts": r["tier_counts"],
                "strong_steps": strong_n,
                "success_rate": r.get("success_rate"),
                "cost_per_success_usd": r.get("cost_per_success_usd"),
            }
        )
    rows.sort(key=lambda x: x["routed_cost_usd"])

    # Prefer lowest $ among quality-aware strategies (must still use strong at least once
    # when the trace has plan/escalate/high-risk work — otherwise lowest $ that isn't random).
    needs_strong = any(
        s.type.value in {"plan", "escalate"} or s.risk == "high" or s.failures >= 1 for s in steps
    )
    candidates = [r for r in rows if r["strategy"] not in _RECOMMEND_EXCLUDE]
    if needs_strong:
        with_strong = [r for r in candidates if r["strong_steps"] >= 1]
        if with_strong:
            candidates = with_strong
    candidates.sort(key=lambda x: x["routed_cost_usd"])
    best = candidates[0] if candidates else (rows[0] if rows else None)

    reason = None
    if best:
        reason = (
            f"lowest simulated $ among quality-aware strategies "
            f"({best['routed_cost_usd']:.4f} USD, {best['savings_pct']}% vs frontier-only; "
            f"excludes random A/B baseline)"
        )

    return {
        "strategies": names,
        "rows": rows,
        "recommendation": best["strategy"] if best else None,
        "recommendation_reason": reason,
    }


def simulate_path(
    path: Path | None = None,
    *,
    scenario_id: str | None = None,
    strategy: str = "stage",
    compare: bool = False,
    strategies: list[str] | None = None,
    scenarios_path: Path | None = None,
) -> dict[str, Any]:
    if path is not None:
        tid, steps, meta = load_trace(path)
        # If path is scenarios bundle and scenario_id set, resolve
        if scenario_id and path.name.endswith("scenarios.json"):
            sc = get_scenario(scenario_id, path)
            steps = scenario_steps(sc)
            tid = scenario_id
            meta = {"title": sc.get("title")}
        label = tid
    elif scenario_id:
        sc = get_scenario(scenario_id, scenarios_path)
        steps = scenario_steps(sc)
        label = scenario_id
        meta = {"title": sc.get("title")}
    else:
        # default first scenario
        sc = load_scenarios(scenarios_path)[0]
        steps = scenario_steps(sc)
        label = str(sc["id"])
        meta = {"title": sc.get("title")}

    if compare:
        cmp = compare_strategies(steps, strategies=strategies)
        return {"id": label, "meta": meta, "mode": "compare", **cmp}

    sim = simulate_steps(steps, strategy)
    return {"id": label, "meta": meta, "mode": "simulate", **sim}
