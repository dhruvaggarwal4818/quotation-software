# quotation-software

Software that makes pricing and quoting easier.

## Stack

- Language and framework: Python 3 + Flask (server-rendered Jinja templates), tests with pytest
- Install command: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`
- Test command: `.venv/bin/python -m pytest`
- Run command: `.venv/bin/python app.py` (listens on `PORT`, default 5000)

Layout: app factory `create_app()` in `quotation/__init__.py`, templates in
`quotation/templates/`, tests in `tests/` using Flask's test client (fixture
`client` in `tests/conftest.py`). Pin dependencies in `requirements.txt`.

Every factory agent reads this file to learn the language, test command and
conventions, so keep it short and current.

## Conventions

- Small, focused changes. One feature per branch.
- Every feature ships with tests that cover its acceptance criteria.
- Commit messages: imperative mood, one line summary (`Add price list loader`).
- No secrets in the repo. Configuration comes from environment variables.

## Software factory

Features are built by the `/factory` skill. See `README.md` for how it works.
Only the orchestrator writes `factory/board.json`.
