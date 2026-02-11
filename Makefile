.PHONY: install lint test verify

install:
	python -m pip install -e ".[dev]"

lint:
	ruff check .
	ruff format --check .

test:
	pytest -q

verify: lint test
