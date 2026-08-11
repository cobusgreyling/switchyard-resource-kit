#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

cmd="${1:-demo}"

if [[ ! -d .venv ]]; then
  python3 -m venv .venv
  .venv/bin/pip install -U pip
  .venv/bin/pip install -r requirements.txt
fi

case "$cmd" in
  demo)
    exec .venv/bin/python app.py
    ;;
  offline)
    OFFLINE=1 exec .venv/bin/python app.py
    ;;
  examples)
    for f in examples/0*.py; do
      echo "===== $f ====="
      .venv/bin/python "$f"
    done
    ;;
  test)
    exec .venv/bin/pytest -q tests/
    ;;
  ops)
    shift || true
    exec .venv/bin/switchyard-ops "$@"
    ;;
  *)
    echo "Usage: $0 {demo|offline|examples|test|ops}"
    echo "  ops args are passed to switchyard-ops, e.g.:"
    echo "    $0 ops report --scenario coding-pr"
    echo "    $0 ops emit-toml --strategy stage -o routes.toml"
    exit 1
    ;;
esac
