"""Regression tests for bare URLs that contain parentheses (issue #140)."""

import nbformat

WIKI = "https://en.wikipedia.org/wiki/Cohesion_(computer_science)"


def collected(pytester, *args):
    result = pytester.runpytest_subprocess("--check-links", "--collect-only", "-q", *args)
    found = []
    for line in result.outlines:
        marker = "<a href="
        if "::" in line and marker in line:
            found.append(line.split(marker, 1)[1].rstrip(">"))
    return found


def test_markdown_bare_url_keeps_balanced_parentheses(pytester):
    (pytester.path / "doc.md").write_text(f"See {WIKI} here\n", encoding="utf8")
    assert collected(pytester, "doc.md") == [WIKI]


def test_notebook_bare_url_keeps_balanced_parentheses(pytester):
    nb = nbformat.v4.new_notebook(cells=[nbformat.v4.new_markdown_cell(f"See {WIKI} here")])
    nbformat.write(nb, str(pytester.path / "doc.ipynb"))
    assert collected(pytester, "doc.ipynb") == [WIKI]


def test_bare_url_inside_prose_parentheses(pytester):
    (pytester.path / "doc.md").write_text("See (https://example.com/a_(b)) now\n", encoding="utf8")
    assert collected(pytester, "doc.md") == ["https://example.com/a_(b)"]


def test_bare_url_with_nested_parentheses(pytester):
    (pytester.path / "doc.md").write_text(
        "See https://example.com/a_(b_(c)) now\n", encoding="utf8"
    )
    assert collected(pytester, "doc.md") == ["https://example.com/a_(b_(c))"]


def test_unmatched_closing_parenthesis_stays_outside(pytester):
    (pytester.path / "doc.md").write_text("(see https://example.com/a) now\n", encoding="utf8")
    assert collected(pytester, "doc.md") == ["https://example.com/a"]


def test_explicit_markdown_link_keeps_parentheses(pytester):
    (pytester.path / "doc.md").write_text(f"[wiki]({WIKI})\n", encoding="utf8")
    assert collected(pytester, "doc.md") == [WIKI]
