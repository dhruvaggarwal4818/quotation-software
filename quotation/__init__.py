"""Quotation Software: pricing and quoting made easier."""

import os
from pathlib import Path

from flask import Flask, render_template

from quotation.price_list import load_price_list

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PRICE_LIST_CSV = str(REPO_ROOT / "data" / "price_list.csv")


def create_app():
    app = Flask(__name__)
    app.config["PRICE_LIST_CSV"] = os.environ.get("PRICE_LIST_CSV") or DEFAULT_PRICE_LIST_CSV

    @app.template_filter("price")
    def format_price(value):
        """Show a Decimal with exactly two decimal places, without float rounding."""
        return f"{value:.2f}"

    @app.get("/")
    def home():
        return render_template("home.html")

    @app.get("/prices")
    def prices():
        products, error = None, None
        try:
            products = load_price_list(app.config["PRICE_LIST_CSV"])
        except FileNotFoundError:
            error = "Price list file not found."
        except ValueError as exc:
            error = f"Invalid price list: {exc}."
        except OSError:
            error = "Price list file could not be read."
        return render_template("prices.html", products=products, error=error)

    return app
