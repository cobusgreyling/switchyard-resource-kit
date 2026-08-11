.PHONY: install demo demo-offline examples test eval clean

VENV ?= .venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip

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

test: install
	$(VENV)/bin/pytest -q tests/

eval: examples

clean:
	rm -rf $(VENV) .pytest_cache **/__pycache__
