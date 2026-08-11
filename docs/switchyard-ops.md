# switchyard-ops

Routing **ops layer** that sits on top of [NVIDIA NeMo Switchyard](https://github.com/NVIDIA-NeMo/Switchyard).

## What it is

| Piece | Role |
|-------|------|
| Official Switchyard | Live proxy / library — routes real LLM traffic |
| **switchyard-ops** | Offline simulate → tokenomics report → emit `routes.toml` |

It does **not** replace `switchyard-server`. It helps you **choose a strategy and config** before (and after) you deploy.

## Install

```bash
pip install -e .
# or
pip install -r requirements.txt
```

Entry point: `switchyard-ops` (also `python -m switchyard_ops`).

## Commands

### `report` (default path)

Compares strategies on a scenario or trace; prints a recommendation.

```bash
switchyard-ops report --scenario coding-pr
switchyard-ops report --trace my_trace.json -o report.md
switchyard-ops report --scenario refund-investigation --format json
```

### `simulate`

Single strategy, step-by-step routing table.

```bash
switchyard-ops simulate --scenario simple-qa --strategy classifier
switchyard-ops simulate --trace my_trace.json --strategy stage --compare
```

### `emit-toml`

Writes a **native** Switchyard server config for the chosen strategy family.

```bash
switchyard-ops emit-toml --strategy stage --route-id agent-route -o routes.toml
switchyard-ops emit-toml --strategy escalation --strong-model anthropic/claude-sonnet-4
```

Then:

```bash
switchyard-server --config routes.toml --dry-run
switchyard-server --config routes.toml --host 127.0.0.1 --port 4000
```

### Discovery

```bash
switchyard-ops strategies
switchyard-ops scenarios
```

## Strategy → TOML mapping

| CLI strategy | Emitted route type |
|--------------|-------------------|
| `stage`, `policy` | `stage_router` |
| `classifier` | `llm_classifier` mode `capability` |
| `escalation` | `llm_classifier` mode `escalation` |
| `random` | `random` 30/70 |
| `frontier_only` | `passthrough` → strong |

## Trace format

See [`data/trace.schema.json`](../data/trace.schema.json).

Minimum fields per step: `type`, `content`.  
Token fields (`tokens_in`, `tokens_out`) drive cost estimates.  
`signals` drive stage-router behaviour (`tool_result`, `error`, `test_fail`, …).

## Library

```python
from switchyard_ops.simulate import simulate_scenario, compare_strategies
from switchyard_ops.loaders import get_scenario, scenario_steps
from switchyard_ops.emit_toml import EmitOptions, emit_toml

steps = scenario_steps(get_scenario("coding-pr"))
print(compare_strategies(steps)["recommendation"])
print(emit_toml(EmitOptions(strategy="stage"))[:120])
```

## Limits (intentional)

- Routers are **educational approximations**, not a bit-for-bit copy of Rust stage scoring.
- Prices are illustrative defaults — override with your provider rates for real $ decisions.
- Always validate emitted TOML with `switchyard-server --dry-run` against your pinned Switchyard version.
