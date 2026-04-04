.PHONY: install test lint tree

install:
	pip install -e ".[dev]"

test:
	pytest

lint:
	ruff check src tests

tree:
	find . -maxdepth 3 | sort
