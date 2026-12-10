import re
from pathlib import Path


def test_home_returns_200_html(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.mimetype == "text/html"


def test_home_shows_product_name_and_description(client):
    body = client.get("/").get_data(as_text=True)
    assert "Quotation Software" in body
    assert "Pricing and quoting made easier" in body


def test_home_is_html_document_with_title(client):
    body = client.get("/").get_data(as_text=True)
    assert body.lstrip().lower().startswith("<!doctype html>")
    match = re.search(r"<title>(.*?)</title>", body, re.IGNORECASE | re.DOTALL)
    assert match is not None
    assert "Quotation Software" in match.group(1)


def test_unknown_path_returns_404(client):
    assert client.get("/does-not-exist").status_code == 404


def test_claude_md_stack_section_is_filled_in():
    text = (Path(__file__).resolve().parent.parent / "CLAUDE.md").read_text()
    stack = text.split("## Stack", 1)[1].split("\n## ", 1)[0]
    assert "Not chosen yet" not in stack
    for label in ("Language and framework:", "Install command:", "Test command:", "Run command:"):
        line = next(l for l in stack.splitlines() if label in l)
        assert line.split(label, 1)[1].strip(" `"), f"{label} is empty"
