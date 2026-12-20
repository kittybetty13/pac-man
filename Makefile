run:
	uv run python3 pac-man.py config.json

install:
	uv sync


debug:
	uv run python3 -m pdb pac-man.py config.json

clean:
	uv run cleanpy .

lint:
	uv run flake8 .
	uv run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs