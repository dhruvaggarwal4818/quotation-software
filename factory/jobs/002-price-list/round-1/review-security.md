VERDICT: PASS

## Findings
- [nit] quotation/price_list.py:17 — `_parse_price` accepts any finite Decimal, including exponent forms such as `1E+999999999`. The `price` filter (`f"{value:.2f}"`, quotation/__init__.py:21) would then try to build a string with about a billion digits on every `/prices` request, which uses a lot of CPU and memory. The CSV is maintained by an operator, not uploaded by users, so this is low risk. — Reject exponent notation or cap the magnitude/digit count in `_parse_price` (for example `value.adjusted() > 15` -> invalid).
- [nit] quotation/__init__.py:35 — The `ValueError` text, including the raw `unit_price` cell and `csv.Error` text, is shown on the page. Jinja autoescaping (`.html` template) prevents XSS, and no filesystem path is shown, so this is acceptable. Just keep that in mind if the message is ever rendered with `|safe` or `Markup`.
- [nit] quotation/__init__.py:31 — `/prices` has no authentication. That matches the spec and the rest of the app, which has no auth yet. Be aware that anyone who can reach the server can read the full price list.

No injection risks: no SQL, no shell, and the file is read with `open()` on a path that only comes from operator config. No secrets, no new dependencies, and no prices a user could tamper with, since prices come only from the server-side CSV and the route accepts no input.
