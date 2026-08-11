<p align="center">
  <img src="assets/header.jpg" alt="NVIDIA NeMo Switchyard — multi-model LLM routing" width="100%" />
</p>

<h1 align="center">Switchyard Resource Kit</h1>

<p align="center">
  <strong>The practical companion to <a href="https://github.com/NVIDIA-NeMo/Switchyard">NVIDIA NeMo Switchyard</a></strong><br/>
  Route every agent step to the right model · cut cost · keep quality · ship today
</p>

<p align="center">
  <a href="#quick-start"><img src="https://img.shields.io/badge/quick_start-2_min-76b900?style=flat-square" alt="Quick start" /></a>
  <a href="#examples"><img src="https://img.shields.io/badge/examples-01–07-0a0f0c?style=flat-square" alt="Examples" /></a>
  <a href="https://github.com/NVIDIA-NeMo/Switchyard"><img src="https://img.shields.io/badge/upstream-NVIDIA--NeMo%2FSwitchyard-76b900?style=flat-square" alt="Upstream" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache_2.0-blue?style=flat-square" alt="License" /></a>
</p>

---

## Why this repo exists

[**Switchyard**](https://github.com/NVIDIA-NeMo/Switchyard) is NVIDIA’s open-source **Rust proxy + library for LLM traffic**. It sits between clients and model backends, **routes** each request, **translates** OpenAI ↔ Anthropic protocols, and exposes **typed routing algorithms**.

This repo is **not a fork**. It is two layers:

| Layer | What | Status |
|-------|------|--------|
| **switchyard-ops** | CLI that sits **on top**: simulate strategies on traces → report `$` → **emit `routes.toml`** for official `switchyard-server` | Product v0 |
| **Resource kit** | Lab UI, examples 01–07, cookbooks, sample configs | On-ramp |

| You want… | You get… |
|-----------|----------|
| “Is multi-model worth it on *my* steps?” | `switchyard-ops report` |
| Deployable Switchyard config | `switchyard-ops emit-toml` |
| Instant intuition | Interactive **lab** + tokenomics UI |
| Mental models | Educational routers mirroring real strategies |
| Coding-agent path | Claude Code / Codex / OpenClaw recipes |
| Zero keys | Full offline demos |

```text
your agent traces
      │
      ▼
 switchyard-ops   simulate · report · emit-toml
      │
      ▼
 routes.toml  ──►  NVIDIA switchyard-server  ──►  models
```

```text
  Claude Code / Codex / your agent / curl
              │  OpenAI or Anthropic API
              ▼
     ┌─────────────────────┐
     │     SWITCHYARD      │  route · translate · metrics
     │  classifier│stage│  │
     │  escalate │random   │
     └──────────┬──────────┘
        ┌───────┼────────┐
        ▼       ▼        ▼
     strong   weak/    local
     frontier lightning  vLLM/NIM
```

---

## The problem Switchyard solves

Agent workloads are **not one model**. A single task walks through very different cognitive loads:

| Step | Reality | Bad default |
|------|---------|-------------|
| Plan / decompose | Needs deep reasoning | Mini model → quality cliff |
| Tool calls / format / validate | High volume, lower novelty | Opus on every `grep` → cost spiral |
| Verify / security / policy | Asymmetric risk | Cheap model → silent fails |
| Recover from errors | Needs a smarter re-try | Same weak model loops forever |

**One fixed model is wrong most of the time.** Switchyard makes routing a **library / proxy concern** instead of brittle `if step == plan` glue in every harness.

NVIDIA’s own materials pair Switchyard with **Nemotron 3.5 Lightning** for high-volume execute steps and report multi-model setups holding frontier-level completion at roughly **~⅓ the cost** of frontier-only runs (vendor-reported — track claims in [`data/claims.json`](data/claims.json)).

---

## Quick start

```bash
git clone https://github.com/cobusgreyling/switchyard-resource-kit.git
cd switchyard-resource-kit

python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt   # installs switchyard-ops CLI

# Product layer — simulate · report · emit-toml (no API key)
switchyard-ops report --scenario coding-pr
switchyard-ops emit-toml --strategy stage -o routes.toml

# Interactive lab
./run.sh offline
# → http://127.0.0.1:7871

# Progressive examples + tests
./run.sh examples
./run.sh test
```

Or with Make:

```bash
make install
make ops            # CLI report + emit-toml smoke
make demo-offline   # lab
make examples       # 01 → 07
make test
```

### Real Switchyard (upstream) in 60 seconds

```bash
# CLI launcher (Claude Code / Codex / OpenClaw)
curl -LsSf https://astral.sh/uv/install.sh | sh && source "$HOME/.local/bin/env"
uv tool install --python 3.12 "nemo-switchyard[cli,server]"

export OPENROUTER_API_KEY="your-key"
switchyard launch claude --model switchyard

# Standalone proxy
cargo install --locked switchyard-server
switchyard-server --config configs/routes.llm_classifier.toml --host 127.0.0.1 --port 4000
curl http://127.0.0.1:4000/health
```

Point any OpenAI-compatible client at `http://127.0.0.1:4000` with `model: "switchyard"` (the route `id`).

---

## switchyard-ops CLI

```bash
# List strategies & bundled scenarios
switchyard-ops strategies
switchyard-ops scenarios

# Compare strategies on a bundled scenario (Markdown report)
switchyard-ops report --scenario coding-pr

# Single strategy + step table
switchyard-ops simulate --scenario refund-investigation --strategy stage

# Your own trace (see data/trace.schema.json)
switchyard-ops report --trace path/to/trace.json -o out/report.md

# Emit production-shaped TOML for official Switchyard
switchyard-ops emit-toml --strategy stage --route-id agent-route -o routes.toml
export OPENROUTER_API_KEY=...
switchyard-server --config routes.toml --dry-run
```

| Command | Purpose |
|---------|---------|
| `simulate` | Replay steps under one strategy |
| `report` | Comparison table + **recommendation** (default) |
| `emit-toml` | Write `routes.toml` for `switchyard-server` |
| `strategies` / `scenarios` | Discovery |

Trace shape (minimal):

```json
{
  "id": "my-run",
  "steps": [
    {"type": "plan", "content": "…", "tokens_in": 1000, "tokens_out": 400},
    {"type": "execute", "content": "…", "signals": ["tool_result"], "tokens_in": 800, "tokens_out": 100}
  ]
}
```

Python API:

```python
from switchyard_ops import make_router, Step, StepType
from switchyard_ops.simulate import simulate_scenario, compare_strategies
from switchyard_ops.emit_toml import emit_toml, EmitOptions

out = simulate_scenario("coding-pr", strategy="stage")
print(out["report"]["savings_pct"])
print(emit_toml(EmitOptions(strategy="stage", route_id="agent-route"))[:200])
```

---

## Examples

| # | Script | What you learn |
|---|--------|----------------|
| **01** | [`examples/01_why_route.py`](examples/01_why_route.py) | Frontier-only vs plan/execute $ |
| **02** | [`examples/02_stage_router.py`](examples/02_stage_router.py) | Tool/error signals pick the tier |
| **03** | [`examples/03_llm_classifier.py`](examples/03_llm_classifier.py) | Content score + threshold tuning |
| **04** | [`examples/04_escalation.py`](examples/04_escalation.py) | Weak-first, judge escalates |
| **05** | [`examples/05_cost_tokenomics.py`](examples/05_cost_tokenomics.py) | Full strategy × scenario table |
| **06** | [`examples/06_agent_workflow.py`](examples/06_agent_workflow.py) | Harness + fake tools + run report |
| **07** | [`examples/07_proxy_client.py`](examples/07_proxy_client.py) | Live proxy client (graceful offline) |

```bash
python examples/01_why_route.py
python examples/05_cost_tokenomics.py
```

### Sample output (tokenomics)

```text
| Scenario            | Strategy    | Routed $ | Frontier $ | Save % |
|---------------------|-------------|---------:|-----------:|-------:|
| refund-investigation| stage       |   0.012… |     0.04…  |   ~70% |
| coding-pr           | stage       |   0.02…  |     0.08…  |   ~65% |
| simple-qa           | classifier  |   0.00…  |     0.02…  |   ~80% |
```

*(Illustrative demo prices — replace with your provider rates in `examples/lib/metrics.py` or env vars.)*

---

## Routing strategies (map to upstream)

| Strategy | Use when | Kit | Official TOML |
|----------|----------|-----|---------------|
| **Stage router** | Coding / tool agents; signals already in the transcript | `StageRouter` | [`configs/routes.stage_router.toml`](configs/routes.stage_router.toml) |
| **LLM classifier** | Content should pick weak vs strong | `LlmClassifierRouter` | [`configs/routes.llm_classifier.toml`](configs/routes.llm_classifier.toml) |
| **Escalation** | Always try cheap first; judge may re-run strong | `EscalationRouter` | [`configs/routes.escalation.toml`](configs/routes.escalation.toml) |
| **Random** | A/B tests, baselines | `RandomRouter` | [`configs/routes.random.toml`](configs/routes.random.toml) |
| **Plan/execute policy** | Simple harness tags (`plan` / `execute` / `verify`) | `SimpleSwitchyard` | combine with stage or tags |
| **Lightning + frontier** | Always-on agents with Nemotron execute tier | — | [`configs/routes.lightning_frontier.toml`](configs/routes.lightning_frontier.toml) |

Official docs: [Routing overview](https://github.com/NVIDIA-NeMo/Switchyard/blob/main/docs/routing_algorithms/overview.md) · [Core concepts](https://github.com/NVIDIA-NeMo/Switchyard/blob/main/docs/core_concepts.md)

---

## Three ways to run Switchyard

### 1. Launcher — coding agents

```bash
switchyard launch claude --model switchyard
switchyard launch codex --model switchyard
switchyard launch openclaw --model switchyard

# Custom deployment
switchyard launch claude --model agent-route --config configs/routes.lightning_frontier.toml
```

The agent keeps its **native API**. Switchyard translates and routes underneath — perfect for pointing Claude Code at open models (vLLM, NIM, Ollama, OpenRouter).

### 2. Server — OpenAI-compatible proxy

```bash
switchyard-server --config configs/routes.llm_classifier.toml --dry-run
switchyard-server --config configs/routes.llm_classifier.toml --host 127.0.0.1 --port 4000

curl http://localhost:4000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"switchyard","messages":[{"role":"user","content":"hello"}]}'
```

### 3. Library — embed in Rust

```toml
[dependencies]
switchyard-libsy = { git = "https://github.com/NVIDIA-NeMo/Switchyard.git" }
switchyard-protocol = { git = "https://github.com/NVIDIA-NeMo/Switchyard.git" }
```

`switchyard-libsy` **never owns HTTP** — it decides the target and hands model calls back to your host. See [Getting Started → Library path](https://github.com/NVIDIA-NeMo/Switchyard/blob/main/docs/getting_started.md#library-path).

---

## Repository map

```text
switchyard-resource-kit/
├── switchyard_ops/            # Product layer (CLI + library)
│   ├── cli.py                 # simulate · report · emit-toml
│   ├── simulate.py · report.py · emit_toml.py
│   └── routers.py             # Offline strategy stand-ins
├── pyproject.toml             # pip install -e .  →  switchyard-ops
├── assets/header.jpg          # Green header banner
├── app.py + static/           # Interactive lab
├── configs/                   # Hand-tuned TOML samples
├── examples/01–07             # Progressive scripts
├── data/                      # Scenarios, pricing, trace.schema.json
├── docs/ · guides/
├── tests/
└── README.md
```

---

## Architecture (mental model)

```mermaid
flowchart LR
  clients["Clients<br/>OpenAI / Anthropic"]
  sy["Switchyard<br/>route · translate · fallback"]
  backends["Backends<br/>OpenRouter · NIM · vLLM · Ollama"]

  clients --> sy --> backends
```

| Layer | Meaning |
|-------|---------|
| **LLM client** | How to reach a provider (`base_url`, wire format, `api_key_env`) |
| **Target** | One upstream model ID on a client |
| **Route** | Client-visible model name + algorithm that picks targets |

Secrets stay in the environment — TOML only names the env var (`api_key_env`).

---

## Cookbooks

| Cookbook | Link |
|----------|------|
| Coding agents through Switchyard | [docs/cookbooks/coding-agents.md](docs/cookbooks/coding-agents.md) |
| Cut agent cost to ~⅓ | [docs/cookbooks/cost-cut.md](docs/cookbooks/cost-cut.md) |
| Multi-provider + local models | [docs/cookbooks/multi-provider.md](docs/cookbooks/multi-provider.md) |
| Concepts deep-dive | [docs/concepts.md](docs/concepts.md) |
| Strategy chooser | [docs/routing-strategies.md](docs/routing-strategies.md) |
| Sources & links | [docs/sources.md](docs/sources.md) |
| Routing playbook | [guides/routing-playbook.md](guides/routing-playbook.md) |

---

## Design tips that actually move the needle

1. **Start with stage or plan/execute tags** before ML classifiers — debuggable, cheap.
2. **Log every step:** `model_id`, latency, tokens in/out, success, `$`. Optimize **$ / successful task**, not tokens alone.
3. **Keep an escalate path** — failures ≥ N → strong tier. Silent weak loops are worse than overspend.
4. **Pair Lightning (or mini) with a frontier** — plan up, execute down, verify by risk.
5. **Privacy:** restricted data → local target (see policy router `restricted_data`).
6. **Re-tune thresholds** after you fine-tune the execute model — the optimal split moves.

---

## Maturity note

Upstream Switchyard is **pre-alpha / experimental** and evolving quickly. Treat production adoption as early-access: pin versions, run `switchyard-server --dry-run`, and keep a trusted fallback. This kit’s Python routers are **educational** — for live traffic use the official Rust server or `switchyard-libsy`.

---

## Ecosystem

| Integration angle | Examples |
|-------------------|----------|
| Agent frameworks | Cognition, LangChain, Nous Research |
| Gateways | Kong AI Gateway, LiteLLM, OpenRouter |
| Models | OpenAI, Anthropic, NVIDIA NIM / Nemotron, vLLM, Ollama |
| Companion model | [Nemotron 3.5 Lightning](https://github.com/NVIDIA-NeMo) for high-volume execute |

---

## Contributing / license

- Examples & kit: **Apache-2.0** ([LICENSE](LICENSE))
- Upstream Switchyard: [Apache-2.0 · NVIDIA Corporation](https://github.com/NVIDIA-NeMo/Switchyard/blob/main/LICENSE)
- Issues against **this kit** → this repo; against **the proxy** → [NVIDIA-NeMo/Switchyard issues](https://github.com/NVIDIA-NeMo/Switchyard/issues)

---

<p align="center">
  <strong>Point the agent at the switchyard. Let the right model take the track.</strong><br/>
  <a href="https://github.com/NVIDIA-NeMo/Switchyard">Official Switchyard</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#examples">Examples</a>
</p>
