# quotation-software

Software that makes pricing and quoting easier.

## Stack

Not chosen yet. The repo starts empty. The first factory job (see
`factory/backlog.md`) picks the language and framework and **must update this
section** with:

- Language and framework:
- Install command:
- Test command:
- Run command:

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
