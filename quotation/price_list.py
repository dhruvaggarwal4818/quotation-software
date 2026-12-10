"""Load the price list from a CSV file with header ``name,unit,unit_price``."""

import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

REQUIRED_COLUMNS = ("name", "unit", "unit_price")


@dataclass(frozen=True)
class Product:
    name: str
    unit: str
    unit_price: Decimal


def _parse_price(raw):
    try:
        value = Decimal(raw)
    except InvalidOperation:
        return None
    if not value.is_finite() or value < 0:
        return None
    return value


def load_price_list(path):
    """Return the products in ``path`` in file order.

    Raises FileNotFoundError if the file does not exist and ValueError (with
    the CSV line number, header = line 1) if the header or a row is invalid.
    """
    products = []
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            header = [(h or "").strip() for h in (reader.fieldnames or [])]
            missing = [c for c in REQUIRED_COLUMNS if c not in header]
            if missing:
                raise ValueError(f"line 1: missing column(s) {', '.join(missing)} in header")
            reader.fieldnames = header
            for row in reader:
                line = reader.line_num
                cells = [v for k, v in row.items() if k is not None]
                if all(v is None or not v.strip() for v in cells):
                    continue
                values = {}
                for col in REQUIRED_COLUMNS:
                    raw = row.get(col)
                    if raw is None:
                        raise ValueError(f"line {line}: missing column '{col}'")
                    values[col] = raw.strip()
                if not values["name"]:
                    raise ValueError(f"line {line}: name is empty")
                price = _parse_price(values["unit_price"])
                if price is None:
                    raise ValueError(
                        f"line {line}: unit_price '{values['unit_price']}' "
                        "is not a non-negative number"
                    )
                products.append(Product(values["name"], values["unit"], price))
    except UnicodeDecodeError:
        raise ValueError("file is not valid UTF-8 text") from None
    except csv.Error as exc:
        raise ValueError(f"malformed CSV: {exc}") from None
    return products
