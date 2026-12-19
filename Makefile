PY ?= python3
VENV = .venv
BIN = $(VENV)/bin

.PHONY: setup run test lint clean

setup:
	$(PY) -m venv $(VENV)
	$(BIN)/pip install -q -e ".[dev]"

run:
	$(BIN)/uvicorn app.main:create_app --factory --reload

test:
	$(BIN)/pytest -q

lint:
	$(BIN)/ruff check . || true

clean:
	rm -rf $(VENV) ledgerline.db .pytest_cache
