VERDICT: PASS

## Test run
`.venv/bin/python -m pytest` → 5 passed in 0.03s

## Findings
- [nit] tests/test_home.py:31 — the CLAUDE.md check uses `l` as a variable name (ambiguous, flake8 E741) — rename to `line`.
- [nit] .gitignore:11 — `node_modules/` is included although the stack is Python — harmless (spec lists it as usual), could be dropped.
- Acceptance criteria 1-6 each have a test (criterion 5 is verified by the test run itself). No files under `factory/` are in the branch diff. `PORT` is read from the environment with default 5000. There are no pricing or rounding concerns in this scaffold.
