"""Removing a task marker must not reinterpret its paragraph as a block."""

import pytest

from markdown_it import MarkdownIt


@pytest.mark.parametrize("text", ["# heading", "> quote", "- child", "1. child", "---"])
def test_task_content_stays_in_its_paragraph(text):
    md = MarkdownIt("gfm-like2", {"linkify": False})
    tokens = md.parse(f"- [x] {text}\n")
    assert [token.type for token in tokens] == [
        "bullet_list_open",
        "list_item_open",
        "paragraph_open",
        "inline",
        "paragraph_close",
        "list_item_close",
        "bullet_list_close",
    ]
    assert tokens[1].meta["checked"] is True
    assert tokens[3].content == text


def test_marker_in_a_setext_heading_is_literal() -> None:
    md = MarkdownIt("gfm-like2", {"linkify": False})
    tokens = md.parse("- [x] heading\n  ---\n")
    assert all("checked" not in token.meta for token in tokens)
    assert (
        next(token for token in tokens if token.type == "inline").content
        == "[x] heading"
    )


@pytest.mark.parametrize(
    ("text", "checked", "content"),
    [
        pytest.param("- [x]   foo\n", True, "foo", id="spaces"),
        pytest.param("- [x] \n  foo\n", True, "foo", id="space-newline"),
        pytest.param("- [x]\tfoo\n", True, "foo", id="tab"),
        pytest.param("- [ ] \tfoo\n", False, "foo", id="space-tab"),
        pytest.param("- [x] 　foo\n", True, "　foo", id="space-ideographic"),
        pytest.param("- [x]　foo\n", None, "[x]　foo", id="ideographic"),
    ],
)
def test_whitespace_after_the_marker(text, checked, content):
    """The paragraph keeps the content it had when the marker was cut before parsing.

    ASCII whitespace after the marker is dropped, as the paragraph rule trims it,
    and no soft break is left at the start; other whitespace is text.
    """
    md = MarkdownIt("gfm-like2", {"linkify": False})
    tokens = md.parse(text)
    assert tokens[1].meta.get("checked") is checked
    assert tokens[3].content == content
    assert [child.type for child in tokens[3].children or []] == ["text"]


@pytest.mark.parametrize(
    ("text", "content"),
    [
        pytest.param("- [x] \n", "", id="empty-tight"),
        pytest.param("- [x] \n\n- b\n", "", id="empty-loose"),
        pytest.param("- [x] \nfoo\n", "foo", id="empty-then-lazy-line"),
    ],
)
def test_task_with_no_text_on_its_line(text, content):
    """A marker with nothing after it is still a task, with a paragraph to hold it.

    A lazy line after it continues that paragraph, as in any list item.
    """
    md = MarkdownIt("gfm-like2", {"linkify": False})
    tokens = md.parse(text)
    assert tokens[1].meta["checked"] is True
    assert tokens[2].type == "paragraph_open"
    assert tokens[3].content == content
