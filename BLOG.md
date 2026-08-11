# Point the Agent at the Switchyard

*A practical introduction to NVIDIA NeMo Switchyard — multi-model routing that treats agent steps as different jobs.*

---

Most production agents still do something naive: **one model for every turn**.

That is how you get $40 overnight bills on tool spam — or silent quality cliffs when you “optimize” by switching everything to a mini model.

**NVIDIA NeMo Switchyard** is a different bet. It is an open-source Rust proxy and library that sits between clients and backends, routes each request with a typed algorithm, and translates OpenAI ↔ Anthropic protocols so coding agents keep their native API.

## The insight

The right model **changes mid-task**:

1. **Plan** — decompose the refund investigation → frontier brain  
2. **Execute** — fetch charges, draft JSON, notify CS → fast specialized model  
3. **Verify** — policy compliance → frontier again if risk is high  
4. **Recover** — tests failed twice → escalate  

Switchyard makes that policy a **deployment**, not a tangle of `if` statements in every harness.

## Strategies that ship

| Strategy | One-liner |
|----------|-----------|
| Stage router | Tool and error signals pick efficient vs capable — almost free |
| LLM classifier | Content score decides weak vs strong |
| Escalation | Always try cheap; judge may re-run expensive |
| Random | Honest A/B for cost experiments |

## What this resource kit adds

The upstream repo is the system of record. This kit is the on-ramp:

- Green interactive **lab** with tokenomics  
- Offline **examples 01–07** you can run without keys  
- Copy-paste **TOML** for `switchyard-server`  
- Cookbooks for coding agents, cost cuts, multi-provider  

```bash
./run.sh offline          # lab on :7871
python examples/01_why_route.py
```

## Pair with Lightning

NVIDIA’s narrative pairs Switchyard with **Nemotron 3.5 Lightning** for high-volume execute steps. Plan up, execute down, measure `$ / successful task`. Vendor materials report large cost reductions versus frontier-only agent runs — re-measure on your traces.

## Get started

1. Run the lab offline.  
2. Skim `docs/routing-strategies.md`.  
3. Install upstream: `uv tool install "nemo-switchyard[cli,server]"`.  
4. `switchyard launch claude --model switchyard`.  
5. Graduate to a custom `configs/routes.lightning_frontier.toml`.

---

*Upstream: [github.com/NVIDIA-NeMo/Switchyard](https://github.com/NVIDIA-NeMo/Switchyard)*  
*Kit examples are Apache-2.0 educational material — not a replacement for the official server.*
