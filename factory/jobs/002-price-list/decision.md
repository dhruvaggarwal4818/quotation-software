APPROVE

Reason: Read-only price list page from a CSV file. All 14 criteria are tested, all four round-1 reviews PASS, there are no open questions and the change is low risk.

## Notes
- Scope: 6 files, about 320 added lines, 185 of them tests. Uses only the stdlib (csv, decimal). No new dependencies, no auth, payments, migrations, deletes or external services. Nothing under `factory/` is in the branch diff.
- Pricing: this change only displays prices. It does no quote, tax or discount maths. Prices are formatted with `f"{value:.2f}"`, which rounds half-even, so a price with three decimals such as 2.665 shows as 2.66. That is harmless while the CSV holds prices with two decimals. Decide on a rounding rule (for example ROUND_HALF_UP) before quote totals are built.
- Security nit: exponent prices such as `1E+999999999` pass validation and could make `/prices` very slow to render. Only an operator edits the CSV, so the risk is low. A small follow-up could cap the magnitude or reject exponent notation.
- `/prices` has no authentication, the same as the rest of the app. Anyone who can reach the server can read the full price list.
- UI/UX nits (not blocking): prices are not right-aligned, the table and error message have no styling, and the error/empty-state messages could say how to fix the CSV.
- I ran the tests on the branch: 29 passed.
