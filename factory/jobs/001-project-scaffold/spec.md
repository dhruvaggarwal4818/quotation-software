# 001-project-scaffold: Project scaffold

## Goal
Developers and later factory jobs get a minimal, runnable web app with a home
page and a working test command, so every later feature has a stack to build on.

## Scope
- In:
  - Pick one simple, mainstream server-rendered web stack with a built-in or
    standard test runner (for example Python + Flask + pytest, or Node + Express
    + a standard test runner). Prefer few dependencies and no build step.
  - A dependency manifest that pins the chosen framework and test runner.
  - One route, `GET /`, returning an HTML home page that shows the product name
    "Quotation Software" and a one-line description (pricing and quoting made
    easier).
  - An automated test suite with at least one test that passes.
  - Fill in the Stack section of `CLAUDE.md` (language and framework, install,
    test and run commands).
  - A `.gitignore` for the stack's usual artifacts (virtualenvs, `node_modules`,
    caches).
- Out:
  - Any pricing, product, quote or CSV functionality (later backlog items).
  - Database, authentication, styling frameworks, frontend build tools,
    Docker, CI configuration, deployment.
  - Navigation or pages other than the home page.

## Acceptance criteria
1. Given the app is running, when a client sends `GET /`, then the response
   status is 200 and the `Content-Type` is HTML (`text/html`).
2. Given the app is running, when a client sends `GET /`, then the response
   body contains the text "Quotation Software".
3. Given the app is running, when a client sends `GET /` , then the body is an
   HTML document with a `<title>` element containing "Quotation Software".
4. Given the app is running, when a client requests an unknown path such as
   `GET /does-not-exist`, then the response status is 404.
5. Given a fresh checkout, when the install command and then the test command
   from `CLAUDE.md` are run, then the test command exits with status 0 and
   reports the tests for criteria 1-4 as passing.
6. Given `CLAUDE.md`, when it is read, then the Stack section names the
   language and framework and gives non-empty install, test and run commands
   (no "Not chosen yet" text remains).

## Notes
- Files likely touched: `CLAUDE.md` (Stack section), a dependency manifest
  (`requirements.txt` or `package.json`), an app entry point, a home page
  template or inline HTML, a tests directory, `.gitignore`.
- Tests should exercise the app in-process (framework test client) rather than
  needing a running server on a fixed port.
- The run command should honour a `PORT` environment variable with a sensible
  default, per the "configuration from environment variables" convention.
- Pick a stack that suits the next backlog items (CSV loading, tables, totals,
  a printable page): server-rendered HTML is enough.
- Do not commit anything under `factory/`.
- Open questions: None.
