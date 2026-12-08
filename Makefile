run:
	uv run python3 pac-man.py config.json

install:
	uv sync

clean:
	uv run cleanpy .

lint:
	uv run flake8 .
	uv run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs