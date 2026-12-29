.PHONY: check
check:
	poetry run pytest -q
	poetry run ruff check
	poetry run ruff format --check
	poetry run pyright
