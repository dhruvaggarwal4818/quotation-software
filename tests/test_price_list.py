import re
from decimal import Decimal
from pathlib import Path

import pytest

from quotation import create_app
from quotation.price_list import load_price_list

HEADER = "name,unit,unit_price\n"
REPO_ROOT = Path(__file__).resolve().parent.parent


def write_csv(tmp_path, text, name="prices.csv"):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


@pytest.fixture
def make_client(tmp_path):
    def _make(csv_text=None, path=None):
        app = create_app()
        app.config.update(TESTING=True)
        if csv_text is not None:
            path = write_csv(tmp_path, csv_text)
        if path is not None:
            app.config["PRICE_LIST_CSV"] = str(path)
        return app.test_client()

    return _make


# --- Loader -----------------------------------------------------------------

def test_ac1_loads_products_in_file_order_with_decimal_prices(tmp_path):
    path = write_csv(tmp_path, HEADER + "Widget,each,12.50\nLabour,hour,40\n")
    products = load_price_list(path)
    assert [(p.name, p.unit, p.unit_price) for p in products] == [
        ("Widget", "each", Decimal("12.50")),
        ("Labour", "hour", Decimal("40")),
    ]
    assert all(isinstance(p.unit_price, Decimal) for p in products)


def test_ac2_strips_whitespace_and_skips_blank_lines(tmp_path):
    path = write_csv(tmp_path, HEADER + "  Widget , each ,  12.50 \n\n   \nLabour,hour,40\n")
    products = load_price_list(path)
    assert [(p.name, p.unit, p.unit_price) for p in products] == [
        ("Widget", "each", Decimal("12.50")),
        ("Labour", "hour", Decimal("40")),
    ]


def test_ac3_header_only_returns_empty_list(tmp_path):
    assert load_price_list(write_csv(tmp_path, HEADER)) == []


@pytest.mark.parametrize(
    "bad_line",
    ["Labour,hour,abc", "Labour,hour,-1", ",hour,5", "Labour,hour", "Labour,hour,NaN", "Labour,hour,"],
)
def test_ac4_invalid_row_raises_value_error_naming_line(tmp_path, bad_line):
    path = write_csv(tmp_path, HEADER + "Widget,each,1\n" + bad_line + "\n")
    with pytest.raises(ValueError, match="line 3"):
        load_price_list(path)


def test_missing_header_column_is_reported_on_line_1(tmp_path):
    with pytest.raises(ValueError, match="line 1"):
        load_price_list(write_csv(tmp_path, "name,unit\nWidget,each\n"))


def test_ac5_missing_file_raises_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_price_list(tmp_path / "nope.csv")


def test_bom_and_extra_columns_are_tolerated(tmp_path):
    path = tmp_path / "bom.csv"
    path.write_bytes("﻿name,unit,unit_price,notes\nWidget,each,1.5,ignored\n".encode("utf-8"))
    products = load_price_list(path)
    assert [(p.name, p.unit, p.unit_price) for p in products] == [("Widget", "each", Decimal("1.5"))]


# --- Route ------------------------------------------------------------------

def test_ac6_prices_page_renders_table_in_file_order(make_client):
    client = make_client(HEADER + "Zeta widget,each,3\nAlpha labour,hour,40\n")
    response = client.get("/prices")
    assert response.status_code == 200
    assert response.mimetype == "text/html"
    body = response.get_data(as_text=True)
    assert "<table>" in body
    headers = re.findall(r"<th[^>]*>(.*?)</th>", body)
    assert headers == ["Name", "Unit", "Unit price"]
    assert "Price list" in re.search(r"<title>(.*?)</title>", body).group(1)
    assert body.index("Zeta widget") < body.index("each") < body.index("Alpha labour") < body.index("hour")


def test_ac7_unit_price_shown_with_two_decimals(make_client):
    body = make_client(HEADER + "Widget,each,12.5\n").get("/prices").get_data(as_text=True)
    assert "12.50" in body


def test_large_price_formatted_without_float_rounding(make_client):
    body = make_client(HEADER + "Big,each,12345678901234567.10\n").get("/prices").get_data(as_text=True)
    assert "12345678901234567.10" in body


def test_ac8_product_name_is_html_escaped(make_client):
    body = make_client(HEADER + "<b>x</b>,each,1\n").get("/prices").get_data(as_text=True)
    assert "<b>x</b>" not in body
    assert "&lt;b&gt;x&lt;/b&gt;" in body


def test_ac9_header_only_shows_no_products(make_client):
    response = make_client(HEADER).get("/prices")
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "No products" in body
    assert "<table" not in body


def test_ac10_missing_file_shows_message_without_table(make_client, tmp_path):
    missing = tmp_path / "secret-dir" / "missing.csv"
    response = make_client(path=missing).get("/prices")
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "could not be loaded" in body
    assert "<table" not in body
    assert str(missing) not in body


def test_ac11_invalid_row_shows_line_number_without_table(make_client):
    response = make_client(HEADER + "Widget,each,1\nLabour,hour,abc\n").get("/prices")
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "line 3" in body
    assert "<table" not in body


# --- Configuration ----------------------------------------------------------

def test_ac12_config_from_env_var(monkeypatch, tmp_path):
    path = str(tmp_path / "custom.csv")
    monkeypatch.setenv("PRICE_LIST_CSV", path)
    assert create_app().config["PRICE_LIST_CSV"] == path


def test_ac12_config_defaults_to_shipped_file(monkeypatch, tmp_path):
    monkeypatch.delenv("PRICE_LIST_CSV", raising=False)
    monkeypatch.chdir(tmp_path)
    value = create_app().config["PRICE_LIST_CSV"]
    assert Path(value).is_absolute()
    assert Path(value) == REPO_ROOT / "data" / "price_list.csv"


def test_ac13_default_config_shows_shipped_sample(monkeypatch, tmp_path):
    monkeypatch.delenv("PRICE_LIST_CSV", raising=False)
    monkeypatch.chdir(tmp_path)
    app = create_app()
    app.config.update(TESTING=True)
    response = app.test_client().get("/prices")
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "<table>" in body
    assert len(re.findall(r"<tbody>.*?</tbody>", body, re.DOTALL)) == 1
    rows = re.findall(r"<tr>\s*<td>", body)
    assert len(rows) >= 3


def test_file_is_reread_on_each_request(make_client, tmp_path):
    client = make_client(HEADER + "First,each,1\n")
    assert "First" in client.get("/prices").get_data(as_text=True)
    write_csv(tmp_path, HEADER + "Second,each,1\n")
    body = client.get("/prices").get_data(as_text=True)
    assert "Second" in body and "First" not in body


# --- Home link --------------------------------------------------------------

def test_ac14_home_links_to_prices(client):
    body = client.get("/").get_data(as_text=True)
    assert re.search(r'<a\s[^>]*href="/prices"', body)
