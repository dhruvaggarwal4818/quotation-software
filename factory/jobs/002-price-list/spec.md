# 002-price-list: Price list from CSV

## Goal
The person preparing quotes gets a price list page that shows every product
(name, unit, unit price) read from a CSV file, so prices live in one editable
file instead of in their head.

## Scope
- In:
  - A CSV format with a header row `name,unit,unit_price` (UTF-8, comma
    separated). `unit_price` is a non-negative decimal number such as `12.50`.
  - A loader function `load_price_list(path)` in a new module
    `quotation/price_list.py` that returns the products in file order, each
    with `name` (str), `unit` (str) and `unit_price` (`decimal.Decimal`).
    Surrounding whitespace in cells is stripped; fully blank lines are skipped.
  - The CSV path comes from app config key `PRICE_LIST_CSV`, set from the
    environment variable `PRICE_LIST_CSV`, defaulting to the shipped sample
    file `data/price_list.csv` (resolved relative to the repo root, not the
    current working directory). The file is read on each request, so edits show
    on reload without a restart.
  - A shipped sample `data/price_list.csv` with 3 to 5 generic placeholder
    products (for example "Sample product A", "Sample service B") and units
    such as `each` and `hour`. No real or industry-specific products.
  - Route `GET /prices` rendering `quotation/templates/prices.html`: a page
    titled "Price list" with an HTML `<table>` whose header cells are Name,
    Unit and Unit price, and one row per product in file order. Unit prices are
    shown with exactly two decimal places (`12.5` shows as `12.50`).
  - A link from the home page to `/prices`.
  - Error handling: if the file is missing, or a row is invalid (missing
    column, empty name, or a `unit_price` that is not a non-negative number),
    the page still returns 200 and shows a readable message instead of the
    table. For an invalid row the message names the CSV line number.
- Out:
  - Editing, adding or deleting products in the UI; uploading CSV files.
  - Currency symbols, locale-specific number formats, tax, discounts.
  - Sorting, filtering, searching or paging the table.
  - Product codes/SKUs, categories or any columns beyond name, unit, unit price.
  - Database storage, caching, styling frameworks.
  - Quote building (next backlog item).

## Acceptance criteria
1. Given a CSV file with header `name,unit,unit_price` and two data rows, when
   `load_price_list(path)` is called, then it returns two products in file
   order with the expected `name`, `unit` and `unit_price`, and `unit_price`
   is a `Decimal`.
2. Given a CSV whose cells have leading/trailing spaces and which contains a
   blank line, when `load_price_list(path)` is called, then values are stripped
   and the blank line produces no product.
3. Given a CSV with a header row only, when `load_price_list(path)` is called,
   then it returns an empty list.
4. Given a CSV where line 3 has `unit_price` `abc` (or `-1`, or an empty
   name, or a missing column), when `load_price_list(path)` is called, then it
   raises `ValueError` whose message contains `line 3`.
5. Given a path to a file that does not exist, when `load_price_list(path)` is
   called, then it raises `FileNotFoundError`.
6. Given `PRICE_LIST_CSV` in app config points to a CSV with two products, when
   a client sends `GET /prices`, then the response is 200, `text/html`, the
   body contains a `<table>` with header cells "Name", "Unit" and
   "Unit price", and both product names and units appear in the body in file
   order.
7. Given a product with `unit_price` `12.5`, when a client sends
   `GET /prices`, then the body shows `12.50`.
8. Given a product name containing HTML such as `<b>x</b>`, when a client
   sends `GET /prices`, then the name is HTML-escaped in the body (the raw
   `<b>x</b>` does not appear).
9. Given `PRICE_LIST_CSV` points to a CSV with a header only, when a client
   sends `GET /prices`, then the response is 200 and the body contains
   "No products".
10. Given `PRICE_LIST_CSV` points to a missing file, when a client sends
    `GET /prices`, then the response is 200, the body contains a message that
    the price list could not be loaded, and no `<table>` is rendered.
11. Given `PRICE_LIST_CSV` points to a CSV with an invalid row on line 3, when
    a client sends `GET /prices`, then the response is 200, the body contains
    `line 3`, and no `<table>` is rendered.
12. Given the environment variable `PRICE_LIST_CSV` is set to a file path, when
    `create_app()` is called, then `app.config["PRICE_LIST_CSV"]` equals that
    path; given it is unset, then the config value is the absolute path of the
    shipped `data/price_list.csv`.
13. Given the default configuration (no `PRICE_LIST_CSV` override), when a
    client sends `GET /prices`, then the response is 200 and the table shows
    at least three products from the shipped sample file.
14. Given the app, when a client sends `GET /`, then the body contains a link
    whose `href` is `/prices`.

## Notes
- Files likely touched: `quotation/__init__.py` (config + route),
  new `quotation/price_list.py`, new `quotation/templates/prices.html`,
  `quotation/templates/home.html` (link), new `data/price_list.csv`,
  new `tests/test_price_list.py`, possibly `tests/conftest.py` (a fixture
  that writes a temp CSV with `tmp_path` and sets `PRICE_LIST_CSV` in config).
  Use `monkeypatch.setenv`/`delenv` for criterion 12.
- Use the standard library `csv` and `decimal` modules; no new dependencies.
- Line numbers in errors are physical CSV lines counting the header as line 1
  (`csv.DictReader.line_num` gives this).
- Open the file with `encoding="utf-8-sig"` so a BOM from spreadsheet exports
  does not corrupt the first header name.
- Extra columns beyond the three are ignored, not an error.
- Do not log or display the full filesystem path in the error message if it
  can be avoided; a short "Price list file not found" is enough.
- Do not commit anything under `factory/`.
- Open questions: None.
