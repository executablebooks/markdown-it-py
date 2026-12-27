"""Tests for the start conditions of the `html_block` rule."""

import pytest

from markdown_it import MarkdownIt
from markdown_it.common.utils import escapeHtml

#: Whitespace that Python's ``\s`` matches and a start condition does not.
#: U+0085 and U+001C to U+001F are not whitespace in JavaScript either, so no
#: version of markdown-it, and no other CommonMark implementation, accepts them.
NON_START_SPACES = [
    "\xa0",
    "\u3000",
    "\u2028",
    "\u2029",
    "\u1680",
    "\u2000",
    "\u200a",
    "\u202f",
    "\u205f",
    "\x0b",
    "\x0c",
    "\x85",
    "\x1c",
    "\x1f",
]


@pytest.mark.parametrize("space", NON_START_SPACES)
@pytest.mark.parametrize(
    "line",
    [
        "<script{}>",  # type 1
        "<pre{}>",
        "<style{}x>",
        "<textarea{}",
        "<div{}>",  # type 6
        '<div{}class="x">',
        "</div{}>",
        "<table{}/>",
    ],
)
def test_start_condition_whitespace_is_space_or_tab(line, space):
    """A tag name may only be followed by a space or a tab (CommonMark 0.31.2
    start conditions 1 and 6, as in markdown-it 15.1.0), so the line is a
    paragraph of escaped text rather than raw html."""
    line = line.format(space)
    md = MarkdownIt("commonmark", {"html": True})
    assert md.render(f"{line}\n<img/src=x onerror=alert(1)>\n") == (
        f"<p>{escapeHtml(line)}\n&lt;img/src=x onerror=alert(1)&gt;</p>\n"
    )
    # nor does it interrupt a paragraph
    assert md.render(f"para\n{line}\n") == f"<p>para\n{escapeHtml(line)}</p>\n"


@pytest.mark.parametrize("space", NON_START_SPACES)
def test_type_7_start_condition_trailing_whitespace(space):
    """A type 7 start condition allows only spaces and tabs after the tag,
    so the tag is inline html and the next line is still markdown."""
    md = MarkdownIt("commonmark", {"html": True})
    assert md.render(f'<a href="x">{space}\n*em*\n') == (
        f'<p><a href="x">{space}\n<em>em</em></p>\n'
    )


@pytest.mark.parametrize("space", [" ", "\t"])
@pytest.mark.parametrize("line", ["<script{}>", "<div{}>", '<a href="x">{}'])
def test_start_condition_space_and_tab_still_start_a_block(line, space):
    """Control: a space or a tab still starts an html block."""
    line = line.format(space)
    md = MarkdownIt("commonmark", {"html": True})
    assert md.render(f"{line}\ntext\n") == f"{line}\ntext\n"
