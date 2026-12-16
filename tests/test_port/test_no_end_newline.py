import pytest

from markdown_it import MarkdownIt


@pytest.mark.parametrize(
    "input,expected",
    [
        ("#", "<h1></h1>\n"),
        ("###", "<h3></h3>\n"),
        ("` `", "<p><code> </code></p>\n"),
        ("``````", "<pre><code></code></pre>\n"),
        ("-", "<ul>\n<li></li>\n</ul>\n"),
        ("1.", "<ol>\n<li></li>\n</ol>\n"),
        (">", "<blockquote></blockquote>\n"),
        ("---", "<hr />\n"),
        ("<h1></h1>", "<h1></h1>"),
        ("p", "<p>p</p>\n"),
        ("[reference]: /url", ""),
        ("    indented code block", "<pre><code>indented code block\n</code></pre>\n"),
        ("> test\n>", "<blockquote>\n<p>test</p>\n</blockquote>\n"),
    ],
)
def test_no_end_newline(input, expected):
    md = MarkdownIt()
    text = md.render(input)
    assert text == expected


@pytest.mark.parametrize(
    "input,expected",
    [
        # html_block types 1-5 run on to the end of the source inside a container,
        # so the quoted empty last line is part of the block
        (
            "> - <!--\n>",
            "<blockquote>\n<ul>\n<li>\n<!--\n</li>\n</ul>\n</blockquote>\n",
        ),
        (
            "> - <?php\n>",
            "<blockquote>\n<ul>\n<li>\n<?php\n</li>\n</ul>\n</blockquote>\n",
        ),
        (
            "> - <!DOCTYPE html\n>",
            "<blockquote>\n<ul>\n<li>\n<!DOCTYPE html\n</li>\n</ul>\n</blockquote>\n",
        ),
        (
            "> - <![CDATA[\n>",
            "<blockquote>\n<ul>\n<li>\n<![CDATA[\n</li>\n</ul>\n</blockquote>\n",
        ),
        (
            "> - <script>\n>",
            "<blockquote>\n<ul>\n<li>\n<script>\n</li>\n</ul>\n</blockquote>\n",
        ),
        (
            "> - <pre>\n>",
            "<blockquote>\n<ul>\n<li>\n<pre>\n</li>\n</ul>\n</blockquote>\n",
        ),
        (
            "> - <style>\n>",
            "<blockquote>\n<ul>\n<li>\n<style>\n</li>\n</ul>\n</blockquote>\n",
        ),
        (
            "> - <textarea>\n>",
            "<blockquote>\n<ul>\n<li>\n<textarea>\n</li>\n</ul>\n</blockquote>\n",
        ),
        # other containers, nesting, tabs, and the last line's own shapes
        (
            "> 1. <!--\n>",
            "<blockquote>\n<ol>\n<li>\n<!--\n</li>\n</ol>\n</blockquote>\n",
        ),
        (
            "> > - <!--\n> >",
            "<blockquote>\n<blockquote>\n<ul>\n<li>\n<!--\n</li>\n</ul>\n</blockquote>\n</blockquote>\n",
        ),
        (
            "- > - <!--\n  >",
            "<ul>\n<li>\n<blockquote>\n<ul>\n<li>\n<!--\n</li>\n</ul>\n</blockquote>\n</li>\n</ul>\n",
        ),
        (
            ">\t- <!--\n>",
            "<blockquote>\n<ul>\n<li>\n<!--\n</li>\n</ul>\n</blockquote>\n",
        ),
        (
            "> -\t<!--\n>",
            "<blockquote>\n<ul>\n<li>\n<!--\n</li>\n</ul>\n</blockquote>\n",
        ),
        (
            "> - <!--\n> ",
            "<blockquote>\n<ul>\n<li>\n<!--\n</li>\n</ul>\n</blockquote>\n",
        ),
        (
            "> - <!--\n>   x\n>",
            "<blockquote>\n<ul>\n<li>\n<!--\nx\n</li>\n</ul>\n</blockquote>\n",
        ),
        (
            "> - <!--\n>\n>",
            "<blockquote>\n<ul>\n<li>\n<!--\n\n</li>\n</ul>\n</blockquote>\n",
        ),
    ],
)
def test_quoted_empty_last_line(input, expected):
    """A quoted empty last line, with no newline after it, starts at the end of
    the source; collecting it into an indented block must not read past the end.
    The expected output is that of markdown-it 15.1.0 (JS).
    """
    md = MarkdownIt("commonmark")
    assert md.render(input) == expected


@pytest.mark.parametrize(
    "input,fence_map,content",
    [
        ("> ```\n>", [0, 2], ""),
        ("> ```\n> ", [0, 2], ""),
        ("> ```\n>  ", [0, 2], " "),
        ("> ```\n>\t", [0, 2], "\t"),
        (">```\n>\t", [0, 2], "\t"),
        ("> ~~~\n> a\n>  ", [0, 3], "a\n "),
        ("> ```\n>   x\n>\t\t", [0, 3], "  x\n\t\t"),
        ("> > ```\n> >  ", [0, 2], " "),
        ("- > ```\n  >  ", [0, 2], " "),
        ("1. > ~~~\n   >\t", [0, 2], "\t"),
        ("> - ```\n>     ", [0, 2], "  "),
    ],
)
def test_fence_keeps_quoted_blank_last_line(input, fence_map, content):
    """An unclosed fence keeps a quoted blank last line, with no newline after it,
    as its last line of content. That line starts at the end of the source.
    The expected values are those of markdown-it 14.1.0 and 15.1.0 (JS).
    """
    tokens = [t for t in MarkdownIt("commonmark").parse(input) if t.type == "fence"]
    assert [(t.map, t.content) for t in tokens] == [(fence_map, content)]


@pytest.mark.parametrize(
    "input,fence_map,content",
    [
        ("> ```\n>\n> x", [0, 3], "\nx"),
        ("> ```\n> ```", [0, 2], ""),
        ("```\n  ", [0, 1], ""),
    ],
)
def test_fence_end_of_source_unchanged(input, fence_map, content):
    """Fences whose last line is not a quoted blank line at the end of the source:
    a blank line before content, a closing fence, and an unquoted whitespace-only
    last line (which is not a line at all). Values from markdown-it 15.1.0 (JS).
    """
    tokens = [t for t in MarkdownIt("commonmark").parse(input) if t.type == "fence"]
    assert [(t.map, t.content) for t in tokens] == [(fence_map, content)]
