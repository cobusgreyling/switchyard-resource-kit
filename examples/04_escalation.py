#!/usr/bin/env python3
"""04 — Escalation router: try efficient first, judge may promote to strong.

Matches Switchyard llm_classifier mode = \"escalation\".
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.metrics import summarize_run
from lib.router import EscalationRouter
from lib.scenarios import get_scenario, scenario_steps


def main() -> int:
    sc = get_scenario("coding-pr")
    steps = scenario_steps(sc)
    router = EscalationRouter(weak="lightning", strong="strong")
    decisions = [router.route(s) for s in steps]
    report = summarize_run(steps, decisions)

    print(f"Scenario: {sc['title']}\n")
    for s, d in zip(steps, decisions):
        flag = "▲ escalate" if d.target == "strong" else "· accept"
        print(f"  {flag:12} {s.type.value:8} {s.content[:50]}")

    print(f"\nRouted ${report['routed_cost_usd']:.4f} | frontier-only ${report['frontier_only_usd']:.4f}")
    print(f"Savings {report['savings_pct']}% with safety net on hard / failed steps.")
    print("\nReal server config: configs/routes.escalation.toml")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
