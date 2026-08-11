"""CLI: switchyard-ops simulate | report | emit-toml | strategies | scenarios."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .emit_toml import EmitOptions, emit_toml, write_toml
from .loaders import DEFAULT_SCENARIOS, list_scenario_ids
from .report import report_json, report_markdown, write_report
from .routers import STRATEGY_NAMES
from .simulate import simulate_path


def _add_common_sim(p: argparse.ArgumentParser) -> None:
    p.add_argument(
        "--trace",
        type=Path,
        default=None,
        help="Path to trace JSON (steps, scenario object, or scenarios bundle)",
    )
    p.add_argument(
        "--scenario",
        default=None,
        help="Scenario id from data/scenarios.json (default: first / with --trace bundle)",
    )
    p.add_argument(
        "--scenarios-file",
        type=Path,
        default=None,
        help=f"Override scenarios JSON (default: {DEFAULT_SCENARIOS})",
    )
    p.add_argument(
        "--strategy",
        default="stage",
        help=f"Strategy name (default: stage). One of: {', '.join(STRATEGY_NAMES)}",
    )
    p.add_argument(
        "--compare",
        action="store_true",
        help="Compare all strategies instead of a single run",
    )
    p.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Write report to this path (.md or .json by suffix / --format)",
    )
    p.add_argument(
        "--format",
        choices=("md", "json", "auto"),
        default="auto",
        help="Output format (default: auto from -o suffix, else md for tty / json if piped intent)",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="switchyard-ops",
        description=(
            "Routing ops on top of NVIDIA NeMo Switchyard: simulate strategies on traces, "
            "report tokenomics, emit routes.toml for switchyard-server."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sim = sub.add_parser("simulate", help="Replay a trace/scenario under a routing strategy")
    _add_common_sim(sim)

    rep = sub.add_parser("report", help="Same as simulate, defaulting to markdown report")
    _add_common_sim(rep)
    rep.set_defaults(compare=True)  # report defaults to comparison unless --strategy-only

    rep.add_argument(
        "--strategy-only",
        action="store_true",
        help="Single-strategy report instead of comparison table",
    )

    em = sub.add_parser("emit-toml", help="Emit switchyard-server routes.toml for a strategy")
    em.add_argument("--strategy", default="stage", help="strategy → route type mapping")
    em.add_argument("--route-id", default="switchyard", help="Client-visible model / route id")
    em.add_argument("--strong-model", default="openai/gpt-4o")
    em.add_argument("--weak-model", default="openai/gpt-4o-mini")
    em.add_argument("--lightning-model", default="nvidia/llama-3.1-nemotron-70b-instruct")
    em.add_argument("--base-url", default="https://openrouter.ai/api/v1")
    em.add_argument("--api-key-env", default="OPENROUTER_API_KEY")
    em.add_argument("--picker", default="efficient_first", choices=("efficient_first", "capable_first"))
    em.add_argument("--confidence-threshold", type=float, default=0.5)
    em.add_argument("--base-threshold", type=float, default=0.5)
    em.add_argument(
        "--efficient",
        choices=("lightning", "weak"),
        default="lightning",
        help="Which model is the efficient tier (default: lightning)",
    )
    em.add_argument("-o", "--output", type=Path, default=None, help="Write TOML to file")

    sub.add_parser("strategies", help="List supported strategy names")
    sc = sub.add_parser("scenarios", help="List bundled scenario ids")
    sc.add_argument("--scenarios-file", type=Path, default=None)

    return parser


def _resolve_format(args: argparse.Namespace) -> str:
    if args.format != "auto":
        return args.format
    if args.output:
        return "json" if args.output.suffix.lower() == ".json" else "md"
    return "md"


def _run_sim(args: argparse.Namespace) -> int:
    if args.cmd == "simulate":
        compare = bool(args.compare)
    else:
        # report: compare unless --strategy-only
        compare = not bool(getattr(args, "strategy_only", False))

    result = simulate_path(
        args.trace,
        scenario_id=args.scenario,
        strategy=args.strategy,
        compare=compare,
        scenarios_path=args.scenarios_file,
    )
    fmt = _resolve_format(args)
    text = report_json(result) if fmt == "json" else report_markdown(result)
    if args.output:
        write_report(result, args.output, fmt=fmt)
        print(f"wrote {args.output}", file=sys.stderr)
    print(text, end="")
    return 0


def _run_emit(args: argparse.Namespace) -> int:
    opt = EmitOptions(
        strategy=args.strategy,
        route_id=args.route_id,
        strong_model=args.strong_model,
        weak_model=args.weak_model,
        lightning_model=args.lightning_model,
        base_url=args.base_url,
        api_key_env=args.api_key_env,
        picker=args.picker,
        confidence_threshold=args.confidence_threshold,
        base_threshold=args.base_threshold,
        use_lightning_as_efficient=(args.efficient == "lightning"),
    )
    if args.output:
        write_toml(args.output, opt)
        print(f"wrote {args.output}", file=sys.stderr)
        print(args.output.read_text(encoding="utf-8"), end="")
    else:
        print(emit_toml(opt), end="")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.cmd == "strategies":
        for s in STRATEGY_NAMES:
            print(s)
        return 0

    if args.cmd == "scenarios":
        for sid in list_scenario_ids(args.scenarios_file):
            print(sid)
        return 0

    if args.cmd == "emit-toml":
        return _run_emit(args)

    if args.cmd in {"simulate", "report"}:
        return _run_sim(args)

    parser.error(f"unknown command {args.cmd}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
