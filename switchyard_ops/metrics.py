"""Tokenomics helpers."""

from __future__ import annotations

from typing import Any

from .models import RouteDecision, Step

DEFAULT_PRICES = {
    "strong": {"in": 3.0, "out": 15.0},
    "weak": {"in": 0.15, "out": 0.6},
    "lightning": {"in": 0.2, "out": 0.6},
    "local": {"in": 0.0, "out": 0.0},
    "frontier": {"in": 3.0, "out": 15.0},
}


def estimate_cost(
    steps: list[dict[str, Any]] | list[Step],
    decisions: list[RouteDecision] | None = None,
    prices: dict[str, dict[str, float]] | None = None,
) -> dict[str, Any]:
    """Estimate USD cost from tokens + routed target tiers."""
    p = prices or DEFAULT_PRICES
    total = 0.0
    by_target: dict[str, float] = {}
    by_tier: dict[str, float] = {}

    for i, step in enumerate(steps):
        if isinstance(step, Step):
            tin, tout = step.tokens_in, step.tokens_out
            target = "lightning"
            if decisions and i < len(decisions):
                target = decisions[i].target
            tier = _tier_of(target)
        else:
            tin = float(step.get("tokens_in", 0))
            tout = float(step.get("tokens_out", 0))
            target = str(step.get("target") or step.get("model") or "lightning")
            tier = str(step.get("tier") or _tier_of(target))

        rates = p.get(tier) or p.get("weak") or {"in": 0.15, "out": 0.6}
        cost = (tin * rates["in"] + tout * rates["out"]) / 1_000_000
        total += cost
        by_target[target] = by_target.get(target, 0.0) + cost
        by_tier[tier] = by_tier.get(tier, 0.0) + cost

    return {
        "total_usd": round(total, 6),
        "by_target": {k: round(v, 6) for k, v in by_target.items()},
        "by_tier": {k: round(v, 6) for k, v in by_tier.items()},
    }


def _tier_of(name: str) -> str:
    n = name.lower()
    if any(x in n for x in ("strong", "frontier", "opus", "ultra", "gpt-4o")):
        if "mini" in n:
            return "weak"
        return "strong"
    if "local" in n:
        return "local"
    if "lightning" in n:
        return "lightning"
    if any(x in n for x in ("weak", "mini", "haiku", "nano")):
        return "weak"
    return "weak"


def summarize_run(
    steps: list[Step],
    decisions: list[RouteDecision],
    prices: dict[str, dict[str, float]] | None = None,
) -> dict[str, Any]:
    cost = estimate_cost(steps, decisions, prices)
    baseline_steps = [
        {
            "tokens_in": s.tokens_in,
            "tokens_out": s.tokens_out,
            "target": "strong",
            "tier": "strong",
        }
        for s in steps
    ]
    baseline = estimate_cost(baseline_steps, prices=prices)
    savings = baseline["total_usd"] - cost["total_usd"]
    pct = (savings / baseline["total_usd"] * 100) if baseline["total_usd"] else 0.0

    tier_counts: dict[str, int] = {}
    for d in decisions:
        t = _tier_of(d.target)
        tier_counts[t] = tier_counts.get(t, 0) + 1

    successes = [s.success for s in steps if s.success is not None]
    success_rate = (sum(1 for x in successes if x) / len(successes)) if successes else None

    return {
        "steps": len(steps),
        "routed_cost_usd": cost["total_usd"],
        "frontier_only_usd": baseline["total_usd"],
        "savings_usd": round(savings, 6),
        "savings_pct": round(pct, 1),
        "tier_counts": tier_counts,
        "by_target": cost["by_target"],
        "success_rate": success_rate,
        "cost_per_success_usd": (
            round(cost["total_usd"] / sum(1 for x in successes if x), 6)
            if successes and any(successes)
            else None
        ),
        "decisions": [
            {
                "target": d.target,
                "model_id": d.model_id,
                "reason": d.reason,
                "strategy": d.strategy,
                "score": d.score,
            }
            for d in decisions
        ],
    }
