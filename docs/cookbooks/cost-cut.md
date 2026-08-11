# Cookbook: Cut agent cost without killing quality

## Target outcome

Move from **frontier-only** agent runs to a **multi-model** policy that:

- Keeps plan / hard verify on a capable model
- Pushes high-volume execute to Lightning / mini
- Escalates on failures

Vendor materials around Switchyard + Nemotron 3.5 Lightning cite roughly **~⅓ cost** vs frontier-only on internal agent benchmarks. Treat that as a directional goal; measure on **your** traces.

## Phase 0 — Measure (1 week)

Tag every harness step:

```python
step_type: plan | execute | verify | escalate
tokens_in, tokens_out, latency_ms, success, model
```

Compute `$ / successful task` with your real prices (`data/pricing.json` as a template).

## Phase 1 — Hard split

```python
def pick(step_type: str) -> str:
    if step_type in {"plan", "replan", "escalate"}:
        return "frontier"
    if step_type == "verify" and risk == "high":
        return "frontier"
    return "lightning"
```

Ship for a week. You now have a baseline vs previous frontier-only.

## Phase 2 — Switchyard

1. Deploy `switchyard-server` with [`configs/routes.lightning_frontier.toml`](../../configs/routes.lightning_frontier.toml).
2. Point the agent or gateway at route id `agent-route`.
3. Prefer **stage_router** so tool noise doesn’t pay classifier tax.

Offline proof in this kit:

```bash
python examples/01_why_route.py
python examples/05_cost_tokenomics.py
```

## Phase 3 — Escalation safety

- `failures >= 2` → strong
- High-risk policy / security verify → strong
- Optional: full escalation route (`configs/routes.escalation.toml`)

## Phase 4 — Domain specialist

Fine-tune Lightning (or your weak tier) on **execute** traces only. Redeploy as `lightning-ft`. Re-tune thresholds — optimal split **moves**.

## Dashboard queries (conceptual)

| Metric | Goal |
|--------|------|
| `$ / successful task` | ↓ |
| p95 task latency | flat or ↓ |
| escalate rate | low single digits if possible |
| verify false-OK rate | ≈ 0 |

## Anti-patterns

- Cutting cost by removing the strong tier entirely
- No logging (you will re-learn the same lessons)
- Classifier on every tool turn when stage signals exist
