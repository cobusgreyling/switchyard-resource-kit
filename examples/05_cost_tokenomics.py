#!/usr/bin/env python3
"""05 — Compare all strategies on every scenario (tokenomics table).

Prints a Markdown-friendly table you can paste into a design doc or PR.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.metrics import summarize_run
from lib.router import (
    EscalationRouter,
    LlmClassifierRouter,
    RandomRouter,
    SimpleSwitchyard,
    StageRouter,
)
from lib.scenarios import load_scenarios, scenario_steps


STRATEGIES = {
    "policy": lambda: SimpleSwitchyard(),
    "stage": lambda: StageRouter(),
    "classifier": lambda: LlmClassifierRouter(base_threshold=0.5),
    "escalation": lambda: EscalationRouter(),
    "random_30/70": lambda: RandomRouter(weights={"strong": 0.3, "weak": 0.7}),
}


def main() -> int:
    scenarios = load_scenarios()
    print("| Scenario | Strategy | Routed $ | Frontier $ | Save % | Strong steps |")
    print("|----------|----------|---------:|-----------:|-------:|-------------:|")

    for sc in scenarios:
        steps = scenario_steps(sc)
        for name, factory in STRATEGIES.items():
            router = factory()
            decisions = [router.route(s) for s in steps]
            r = summarize_run(steps, decisions)
            strong_n = r["tier_counts"].get("strong", 0)
            print(
                f"| {sc['id']} | {name} | {r['routed_cost_usd']:.4f} | "
                f"{r['frontier_only_usd']:.4f} | {r['savings_pct']} | {strong_n} |"
            )

    print("\nNotes:")
    print("- Prices are illustrative defaults in examples/lib/metrics.py")
    print("- NVIDIA materials cite ~1/3 cost vs frontier-only on agent benchmarks with Switchyard")
    print("- Re-run with your token logs for real $ / successful task")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
