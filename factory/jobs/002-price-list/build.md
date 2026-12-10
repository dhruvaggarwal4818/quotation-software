# Build: 002-price-list (round 1)

## What changed
- quotation/price_list.py: new `load_price_list(path)` returning `Product(name, unit, unit_price: Decimal)` in file order. Opens with `utf-8-sig`, strips cells, skips fully blank rows (including whitespace-only and all-empty-cell rows), ignores extra columns. Raises `FileNotFoundError` for a missing file and `ValueError` naming the CSV line (header = line 1) for a missing header column, missing cell, empty name, or a `unit_price` that is not a finite non-negative decimal (rejects `abc`, `-1`, empty, `NaN`, `Infinity`). Non-UTF-8 and malformed CSV are also turned into `ValueError`.
- quotation/__init__.py: `PRICE_LIST_CSV` config from env var, defaulting to absolute path of `data/price_list.csv` relative to the repo root. New `GET /prices` route reads the file on every request; maps `FileNotFoundError` -> "Price list file not found.", `ValueError` -> "Invalid price list: line N: ...", other `OSError` -> generic message. No filesystem path is shown. Adds a `price` template filter that formats Decimals to two places without float conversion.
- quotation/templates/prices.html: "Price list" page with `<table>` (Name, Unit, Unit price), "No products" message for an empty list, alert message and no table on error, link back home.
- quotation/templates/home.html: link to `/prices`.
- data/price_list.csv: four generic sample rows (Sample product A/B `each`, Sample service C/D `hour`).
- tests/test_price_list.py: tests for all acceptance criteria plus edge cases (BOM, extra columns, header missing column, NaN, large-value formatting, re-read on each request, path not leaked).

## Acceptance criteria
1. PASS — test_ac1_loads_products_in_file_order_with_decimal_prices
2. PASS — test_ac2_strips_whitespace_and_skips_blank_lines
3. PASS — test_ac3_header_only_returns_empty_list
4. PASS — test_ac4_invalid_row_raises_value_error_naming_line (parametrized: abc, -1, empty name, missing column, NaN, empty price)
5. PASS — test_ac5_missing_file_raises_file_not_found
6. PASS — test_ac6_prices_page_renders_table_in_file_order
7. PASS — test_ac7_unit_price_shown_with_two_decimals
8. PASS — test_ac8_product_name_is_html_escaped
9. PASS — test_ac9_header_only_shows_no_products
10. PASS — test_ac10_missing_file_shows_message_without_table
11. PASS — test_ac11_invalid_row_shows_line_number_without_table
12. PASS — test_ac12_config_from_env_var, test_ac12_config_defaults_to_shipped_file
13. PASS — test_ac13_default_config_shows_shipped_sample
14. PASS — test_ac14_home_links_to_prices

## Test run
`.venv/bin/python -m pytest` → 29 passed in 0.25s

## Addressed review feedback
- n/a (first build)
