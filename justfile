default:
    @just --list

setup:
    uv sync

test:
    uv run pytest -v

lint:
    uv run ruff check src tests
    uv run mypy src

format:
    uv run ruff format src tests examples
    uv run ruff check --fix src tests examples

# Run the bundled example eval suite (uses a deterministic mock provider)
example:
    uv run python examples/run_example.py
