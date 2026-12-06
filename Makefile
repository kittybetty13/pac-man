run:
	uv run python3 pac-man.py config.json

install:
	uv sync

clean:
	uv run cleanpy .