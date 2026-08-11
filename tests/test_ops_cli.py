"""Tests for switchyard-ops package and CLI."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from switchyard_ops.emit_toml import EmitOptions, emit_toml
from switchyard_ops.loaders import get_scenario, scenario_steps
from switchyard_ops.simulate import compare_strategies, simulate_scenario, simulate_steps
from switchyard_ops.cli import main


def test_simulate_scenario_stage():
    out = simulate_scenario("coding-pr", strategy="stage")
    assert out["strategy"] == "stage"
    assert out["report"]["steps"] == 6
    assert out["report"]["frontier_only_usd"] >= out["report"]["routed_cost_usd"]


def test_compare_recommends_strategy():
    steps = scenario_steps(get_scenario("refund-investigation"))
    cmp = compare_strategies(steps)
    assert cmp["recommendation"]
    assert len(cmp["rows"]) >= 4
    assert cmp["rows"][0]["routed_cost_usd"] <= cmp["rows"][-1]["routed_cost_usd"]


def test_emit_toml_stage_contains_required_keys():
    text = emit_toml(EmitOptions(strategy="stage", route_id="agent-route"))
    assert "type = \"stage_router\"" in text
    assert "id = \"agent-route\"" in text
    assert "confidence_threshold" in text
    assert "picker" in text


def test_emit_toml_escalation():
    text = emit_toml(EmitOptions(strategy="escalation"))
    assert "mode = \"escalation\"" in text
    assert "confirmations" in text


def test_cli_strategies(capsys):
    assert main(["strategies"]) == 0
    out = capsys.readouterr().out
    assert "stage" in out
    assert "classifier" in out


def test_cli_simulate(capsys):
    assert main(["simulate", "--scenario", "simple-qa", "--strategy", "classifier"]) == 0
    out = capsys.readouterr().out
    assert "Tokenomics" in out or "Routed" in out


def test_cli_report_compare(capsys):
    assert main(["report", "--scenario", "coding-pr"]) == 0
    out = capsys.readouterr().out
    assert "Recommendation" in out
    assert "stage" in out or "policy" in out


def test_cli_emit_toml(tmp_path, capsys):
    out_path = tmp_path / "routes.toml"
    assert main(["emit-toml", "--strategy", "stage", "-o", str(out_path)]) == 0
    assert out_path.exists()
    assert "stage_router" in out_path.read_text(encoding="utf-8")


def test_cli_module_entrypoint():
    r = subprocess.run(
        [sys.executable, "-m", "switchyard_ops", "strategies"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0
    assert "stage" in r.stdout
