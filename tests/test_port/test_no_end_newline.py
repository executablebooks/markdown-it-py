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
