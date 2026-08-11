# Choosing a routing strategy

## Decision tree

```text
Do conversation signals (tools, errors) already tell you the difficulty?
  YES → stage_router
  NO  → Does content complexity vary a lot per request?
          YES → llm_classifier
          NO  → Is this an A/B or baseline experiment?
                  YES → random
                  NO  → passthrough (single model) or simple plan/execute policy
```

Prefer **escalation** when:

- You want a hard **cost floor** (always try cheap first)
- A wrong-cheap answer is detectable by a judge
- Latency of a possible double-call is acceptable

## Strategy cards

### Stage router

| | |
|--|--|
| **Best for** | Coding agents, tool loops, long sessions |
| **Signal** | Tool results, test fail, retries, policy checks |
| **Cost of routing** | Near zero (no classifier model call for most turns) |
| **Kit** | `StageRouter` · `examples/02_stage_router.py` |
| **TOML** | `configs/routes.stage_router.toml` |

### LLM classifier

| | |
|--|--|
| **Best for** | Stateless chat, mixed FAQ + hard design questions |
| **Signal** | Request content scored by a judge / weak model |
| **Cost of routing** | Extra classifier call (or free heuristic offline) |
| **Kit** | `LlmClassifierRouter` · `examples/03_llm_classifier.py` |
| **TOML** | `configs/routes.llm_classifier.toml` |
| **Knob** | `base_threshold` — lower → more strong traffic |

### Escalation

| | |
|--|--|
| **Best for** | Cost-first SLAs with quality safety net |
| **Signal** | Judge on weak answer; failures; high risk tags |
| **Cost of routing** | Weak call always; strong only on escalate |
| **Kit** | `EscalationRouter` · `examples/04_escalation.py` |
| **TOML** | `configs/routes.escalation.toml` |

### Random

| | |
|--|--|
| **Best for** | A/B quality vs cost experiments |
| **Signal** | None — weighted coin flip |
| **Kit** | `RandomRouter` · used in `05_cost_tokenomics.py` |
| **TOML** | `configs/routes.random.toml` |

### Plan / execute policy

Not a native Switchyard route type by name — implement via:

- Stage router + harness tags in tool/progress events, or
- Your harness calling different route IDs (`frontier` vs `lightning` passthroughs), or
- Library path with custom algorithm

Kit: `SimpleSwitchyard` · `examples/01_why_route.py` · Lightning+frontier TOML passthroughs.

## Anti-patterns

| Anti-pattern | Fix |
|--------------|-----|
| Strong model for every tool call | Stage / policy: tools → efficient |
| Efficient for novel multi-hour plans | Plan steps → capable |
| Router with no logging | Log model, tokens, success, $ |
| No escalate path | failures ≥ N → strong |
| One giant threshold for all products | Per-route thresholds + dashboards |

## Upstream links

- [Routing overview](https://github.com/NVIDIA-NeMo/Switchyard/blob/main/docs/routing_algorithms/overview.md)
- [LLM classifier](https://github.com/NVIDIA-NeMo/Switchyard/blob/main/docs/routing_algorithms/llm_classifier_routing.md)
- [Stage router](https://github.com/NVIDIA-NeMo/Switchyard/blob/main/docs/routing_algorithms/stage_router_routing.md)
- [Escalation](https://github.com/NVIDIA-NeMo/Switchyard/blob/main/docs/routing_algorithms/escalation_router_routing.md)
