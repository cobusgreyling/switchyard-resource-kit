# Contributing

Thanks for improving the Switchyard Resource Kit.

## Scope

This repository is a **companion kit** (examples, lab, configs, docs).  
Changes to the Rust proxy itself belong in [NVIDIA-NeMo/Switchyard](https://github.com/NVIDIA-NeMo/Switchyard).

## Local checks

```bash
./run.sh examples
./run.sh test
```

## Guidelines

- Keep examples **offline-first** (no required API keys).
- Prefer clear comments over clever abstractions.
- When mirroring upstream TOML fields, link to the official doc page.
- Do not invent vendor performance claims; update `data/claims.json` with sources.

## License

Contributions are accepted under Apache-2.0.
