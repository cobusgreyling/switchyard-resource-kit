# Cookbook: Multi-provider + local models

## Goal

One client-facing model id (`switchyard` / `agent-route`) with backends across:

- OpenRouter / OpenAI / Anthropic
- NVIDIA NIM
- Self-hosted vLLM / Ollama

## Pattern

```text
Client → Switchyard route
            ├─ target strong  → openrouter gpt-4o
            ├─ target lightning → nim / openrouter nemotron
            └─ target local → http://127.0.0.1:8000/v1
```

## TOML sketch

```toml
schema_version = 1

[llm_clients.openrouter]
format = "openai_chat"
base_url = "https://openrouter.ai/api/v1"
api_key_env = "OPENROUTER_API_KEY"

[llm_clients.nvidia]
format = "openai_chat"
base_url = "https://integrate.api.nvidia.com/v1"
api_key_env = "NVIDIA_API_KEY"

[llm_clients.local_vllm]
format = "openai_chat"
base_url = "http://127.0.0.1:8000/v1"
# no api_key_env for open local servers

[targets.strong]
id = "openai/gpt-4o"
llm_client = "openrouter"

[targets.lightning]
id = "nvidia/llama-3.1-nemotron-70b-instruct"
llm_client = "nvidia"

[targets.local]
id = "my-rl-qwen"
llm_client = "local_vllm"

[routes.agent]
id = "agent-route"
type = "stage_router"
efficient_target = "lightning"
capable_target = "strong"

[routes.airgap]
id = "airgap"
type = "passthrough"
target = "local"
```

Full file: [`configs/routes.lightning_frontier.toml`](../../configs/routes.lightning_frontier.toml).

## Protocol mixing

Client can speak **Anthropic Messages** while `llm_clients.*.format = "openai_chat"`. Switchyard translates. Set `format` to match **upstream**, not the client.

## Health checks

```bash
switchyard-server --config routes.toml --dry-run
curl http://127.0.0.1:4000/health
curl http://127.0.0.1:4000/v1/models
```

Dry-run validates schema, env lookup, target refs, and route construction **without** binding a port.

## Privacy-first policy

In harness or custom algorithm:

```text
if data_class == restricted → route id "airgap" (local only)
else → route id "agent-route"
```

Kit analogue: `SimpleSwitchyard` + `step.restricted_data=True`.
