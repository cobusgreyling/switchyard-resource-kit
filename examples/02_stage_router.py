#!/usr/bin/env python3
"""02 — Stage router: tool/error signals pick the tier (no classifier call).

Mirrors Switchyard's stage_router strategy — ideal for coding agents where
conversation already contains tool results and failures.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.metrics import summarize_run
from lib.router import StageRouter
from lib.scenarios import get_scenario, scenario_steps


def main() -> int:
    sc = get_scenario("coding-pr")
    steps = scenario_steps(sc)
    router = StageRouter(efficient="lightning", capable="strong")
    decisions = [router.route(s) for s in steps]
    report = summarize_run(steps, decisions)

    print(f"Scenario: {sc['title']}\n")
    print(f"{'type':8} {'signals':28} → {'target':10} | reason")
    print("-" * 90)
    for s, d in zip(steps, decisions):
        sig = ",".join(s.signals) or "—"
        print(f"{s.type.value:8} {sig:28} → {d.target:10} | {d.reason}")

    print(f"\nCost routed ${report['routed_cost_usd']:.4f} vs frontier-only ${report['frontier_only_usd']:.4f}")
    print(f"Saved {report['savings_pct']}% — errors/escalations still hit capable tier.")
    print("\nReal server config: configs/routes.stage_router.toml")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
