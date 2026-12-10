VERDICT: PASS

## Test run
`.venv/bin/python -m pytest` → 29 passed in 0.11s

## Findings
- [nit] quotation/__init__.py:19 — `f"{value:.2f}"` on a Decimal rounds half-even (2.665 shows 2.66, 2.675 shows 2.68), and a `-0` price renders as `-0.00` — not covered by the spec; if it matters, quantize with ROUND_HALF_UP and normalise negative zero.
- [nit] quotation/price_list.py:19 — `Decimal(raw)` accepts underscores (`1_000`) and exponent forms (`1e2`) — harmless, optionally restrict with a regex.
- [nit] tests/test_price_list.py — there is no test for an empty (zero-byte) file or a non-UTF-8 file, though the loader handles both. Optional.

All 14 acceptance criteria have a matching test. The code follows the CLAUDE.md conventions: stdlib only, config from the environment, no files under `factory/` in the diff, and the path is not leaked in error messages. I found no dead code.
