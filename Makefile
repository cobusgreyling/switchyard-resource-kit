.PHONY: install demo demo-offline examples test eval ops clean

VENV ?= .venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip
OPS := $(VENV)/bin/switchyard-ops

install:
	python3 -m venv $(VENV)
	$(PIP) install -U pip
	$(PIP) install -r requirements.txt

demo: install
	$(PY) app.py

demo-offline: install
	OFFLINE=1 $(PY) app.py

examples: install
	@for f in examples/0*.py; do echo "\n===== $$f ====="; $(PY) $$f || exit 1; done

# Product layer CLI
ops: install
	$(OPS) report --scenario coding-pr
	$(OPS) emit-toml --strategy stage -o /tmp/switchyard-ops-routes.toml
	@echo "emitted /tmp/switchyard-ops-routes.toml"

test: install
	$(VENV)/bin/pytest -q tests/

eval: examples ops

clean:
	rm -rf $(VENV) .pytest_cache **/__pycache__ *.egg-info build dist
