#!/usr/bin/env python3
"""01 — Why multi-model routing exists.

Runs the same agent scenario as frontier-only vs plan/execute routing and
prints tokenomics. No API keys required.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.metrics import estimate_cost, summarize_run
from lib.router import SimpleSwitchyard
from lib.scenarios import get_scenario, scenario_steps


def main() -> int:
    sc = get_scenario("refund-investigation")
    steps = scenario_steps(sc)
    router = SimpleSwitchyard()
    decisions = [router.route(s) for s in steps]
    report = summarize_run(steps, decisions)

    print(f"Scenario: {sc['title']}")
    print(f"{sc['description']}\n")
    print(f"{'step':6} {'type':8} {'target':12} reason")
    print("-" * 72)
    for i, (s, d) in enumerate(zip(steps, decisions), 1):
        print(f"{i:<6} {s.type.value:8} {d.target:12} {d.reason}")

    print("\n=== Tokenomics ===")
    print(f"  Frontier-only cost : ${report['frontier_only_usd']:.4f}")
    print(f"  Routed cost        : ${report['routed_cost_usd']:.4f}")
    print(f"  Savings            : ${report['savings_usd']:.4f} ({report['savings_pct']}%)")
    print(f"  Tier mix           : {report['tier_counts']}")
    print("\nTakeaway: spend strong-tier tokens on cognition, not on every tool call.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
