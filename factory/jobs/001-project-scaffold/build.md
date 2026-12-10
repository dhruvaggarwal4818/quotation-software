# Build: 001-project-scaffold (round 1)

## What changed
- `requirements.txt`: pins Flask==3.1.3 and pytest==9.2.0 (no other direct dependencies, no build step).
- `quotation/__init__.py`: `create_app()` app factory with the single `GET /` route.
- `quotation/templates/home.html`: HTML5 home page, `<title>` and `<h1>` "Quotation Software", one-line description "Pricing and quoting made easier."
- `app.py`: run entry point. Reads `PORT` from the environment (default 5000) and binds to 127.0.0.1.
- `tests/conftest.py`: `client` fixture using Flask's in-process test client.
- `tests/test_home.py`: tests for acceptance criteria 1-4 and 6.
- `.gitignore`: virtualenvs, `__pycache__`, `.pytest_cache`, `node_modules`, `.env`, etc.
- `CLAUDE.md`: filled in the Stack section (language/framework, install, test and run commands, plus a short layout note).

## Acceptance criteria
1. PASS — `tests/test_home.py::test_home_returns_200_html`
2. PASS — `tests/test_home.py::test_home_shows_product_name_and_description`
3. PASS — `tests/test_home.py::test_home_is_html_document_with_title`
4. PASS — `tests/test_home.py::test_unknown_path_returns_404`
5. PASS — checked by hand: cloned the branch into a temp dir, ran the install command and then the test command from `CLAUDE.md`. Result: `5 passed`, exit status 0. Also started `PORT=5055 .venv/bin/python app.py` and `GET /` returned 200.
6. PASS — `tests/test_home.py::test_claude_md_stack_section_is_filled_in`

## Test run
`.venv/bin/python -m pytest` → `5 passed in 0.05s`

## Addressed review feedback
- n/a (first build)
