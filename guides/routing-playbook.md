# Routing playbook

## Goal

Spend **strong-tier** tokens on cognition. Spend **efficient-tier** tokens on volume.

## Week 1 — Baseline

1. Run agents frontier-only.
2. Log step type, tokens, latency, success.
3. Identify top token sinks (usually tool-heavy execute).

## Week 2 — Hard split

```text
plan | architecture | security_review  → strong
execute | format | validate            → lightning / weak
verify high_risk                       → strong
failures >= 2                          → strong
```

Use kit example `01` offline, then wire passthrough routes in Switchyard.

## Week 3 — Switchyard stage router

Deploy `configs/routes.stage_router.toml` or `routes.lightning_frontier.toml`.

Point coding agents via:

```bash
switchyard launch codex --model agent-route --config configs/routes.lightning_frontier.toml
```

## Week 4 — Tokenomics dashboard

Per step:

| Field | Why |
|-------|-----|
| model / target | Who ran |
| tokens in/out | Cost basis |
| latency | SLO |
| success | Quality |
| escalate? | Safety net usage |

Optimize **$ / successful task** and **p95 task time**.

## Policy recipes

### Cost saver

```text
default → lightning
plan|architecture|security → strong
lightning_failures >= 2 → strong
```

### Privacy first

```text
restricted → local
else → cost saver
```

### Quality first (still multi-model)

```text
plan → strong
execute → lightning
verify high_risk → strong
else verify → lightning
```

## Code in this kit

| File | Use |
|------|-----|
| `examples/lib/router.py` | All educational strategies |
| `examples/05_cost_tokenomics.py` | Compare strategies |
| `examples/06_agent_workflow.py` | Harness-shaped run |
| `app.py` | Interactive lab |
