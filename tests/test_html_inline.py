"""Tests for the `html_inline` rule, and the tag regexps it shares with `html_block`."""

import importlib

import pytest

from markdown_it import MarkdownIt
from markdown_it.common.utils import escapeHtml


@pytest.mark.parametrize(
    "src",
    [
        "<a>",  # open tag
        "<a/>",  # self-closing open tag
        "</a>",  # close tag
        "<!-->",  # short comment
        "<!--->",  # short comment
        "<!---->",  # shortest full comment
        "<??>",  # empty processing instruction
        "<!a>",  # declaration
        "<![CDATA[]]>",  # empty CDATA section
    ],
)
def test_shortest_constructs(src):
    """The shortest legal form of each construct is passed through as raw html."""
    assert MarkdownIt("commonmark").renderInline(src) == src


@pytest.mark.parametrize("opener", ["<![CDATA[", "<!--", "<?", "<!a", "<a", "</a"])
def test_unterminated_openers_skip_the_regex(opener, monkeypatch):
    """A run of openers that are never terminated must not run the tag regex.

    Every alternative of ``HTML_TAG_RE`` ends in a specific terminator, and its
    lazy sub-patterns rescan to the end of the input on each failed attempt,
    which made such runs quadratic.  ``html_inline`` now rejects an opener in
    constant time when the terminator it needs cannot occur, so the regex is
    never invoked here; before the fix it ran once per opener.
    """
    module = importlib.import_module("markdown_it.rules_inline.html_inline")

    real = module.HTML_TAG_RE
    calls = []

    class Counting:
        def match(self, *args, **kwargs):
            calls.append(args[1] if len(args) > 1 else None)
            return real.match(*args, **kwargs)

    monkeypatch.setattr(module, "HTML_TAG_RE", Counting())
    src = "x" + opener * 1_000  # leading "x" keeps it out of `html_block`
    html = MarkdownIt("commonmark").render(src)
    assert calls == []
    # the openers all render as escaped text
    assert html == "<p>x" + (opener.replace("<", "&lt;")) * 1_000 + "</p>\n"


def test_terminated_constructs_still_reach_the_regex(monkeypatch):
    """The quick-reject must be exactly that: a terminated construct is still
    handed to the regex and parsed as before."""
    module = importlib.import_module("markdown_it.rules_inline.html_inline")

    real = module.HTML_TAG_RE
    calls = []

    class Counting:
        def match(self, *args, **kwargs):
            calls.append(1)
            return real.match(*args, **kwargs)

    monkeypatch.setattr(module, "HTML_TAG_RE", Counting())
    src = "x <!-- c --> <?pi?> <![CDATA[d]]> <!D> <a>b</a>"
    html = MarkdownIt("commonmark").render(src)
    assert calls, "expected the regex to run for terminated constructs"
    assert html == "<p>" + src + "</p>\n"


@pytest.mark.parametrize(
    "src",
    [
        "<!-- note --->",  # the comment text ends with "-"
        "<!--- note --->",
        "<!----->",
        "<!------>",
        "<!-- note ---->",
        "<!-- a -- b --->",
    ],
)
def test_comment_text_may_end_with_hyphen(src):
    """CommonMark 0.31 only forbids ``-->`` inside the text of an HTML comment."""
    assert MarkdownIt("commonmark").renderInline(src) == src
    assert MarkdownIt("commonmark").render(f"x {src} y") == f"<p>x {src} y</p>\n"


@pytest.mark.timeout(5)
@pytest.mark.parametrize("unit", ["<!--", "<!-- a -"])
def test_comment_openers_before_one_closer_are_not_quadratic(unit):
    """Many comment openers followed by a single ``-->`` must stay fast.

    With the previous comment grammar a comment whose text ends in ``-`` could
    not match, so once a ``-->`` occurred later in the input, every opener ran a
    regex that scanned to the end of the input and then failed: quadratic time,
    taking minutes for these inputs. Now the first opener matches up to the
    first ``-->``, which here is the whole input.
    """
    src = "x " + unit * 20_000 + "-->"
    assert MarkdownIt("commonmark").render(src) == "<p>" + src + "</p>\n"


@pytest.mark.parametrize(
    "src,expected",
    [
        # a comment ends at the first `-->`, even when its text ends with "-" ...
        (
            "x <!-- a --> *b* <!-- c --> y",
            "<p>x <!-- a --> <em>b</em> <!-- c --> y</p>\n",
        ),
        ("x <!-- a ---> *b* --> y", "<p>x <!-- a ---> <em>b</em> --&gt; y</p>\n"),
        # ... and `--!>` does not end it
        ("x <!-- a --!> *b* --> y", "<p>x <!-- a --!> *b* --> y</p>\n"),
    ],
)
def test_comment_ends_at_first_closer(src, expected):
    """An HTML comment runs to the first ``-->`` and no further (CommonMark 0.31.2).

    The previous grammar could not end a comment at a ``-->`` preceded by ``-``,
    so it ran on to a later ``-->``; a greedy match would do the same.
    """
    assert MarkdownIt("commonmark").render(src) == expected


#: Whitespace that Python's ``\s`` matches and the HTML tag grammar does not.
#: The first four are also valid in an unquoted attribute value.
NON_TAG_SPACES = ["\xa0", "\u3000", "\x85", "\u2028", "\x1c", "\x0b", "\x0c"]


@pytest.mark.timeout(5)
@pytest.mark.parametrize("space", ["\xa0", "\u3000", "\x85", "\u2028"])
@pytest.mark.parametrize("prefix,suffix", [("", "="), ("x ", "= >")])
def test_tag_attributes_separated_by_unicode_spaces(prefix, suffix, space):
    """Port of markdown-it 15.1.0's pathological test (``d685772``).

    A non-ASCII space between attributes matched both the ``\\s`` that
    separates attributes and the unquoted attribute value, so a tag that
    fails to close backtracked exponentially: about 170 bytes took over ten
    seconds, and each attribute added roughly doubled it.  The tag regexps now
    use ASCII whitespace, as the spec and upstream do.  The empty prefix
    reaches the regexp through `html_block`, ``"x "`` through `html_inline`.
    """
    src = prefix + "<b" + f" a=x{space}y" * 50 + suffix
    assert MarkdownIt().render(src) == f"<p>{escapeHtml(src)}</p>\n"


@pytest.mark.parametrize("space", NON_TAG_SPACES)
@pytest.mark.parametrize(
    "tag",
    [
        '<b{}c="d">',
        "</b{}>",
        "<b c{}>",
        "<b c{}/>",
        '<b c{}="d">',
        '<b c={}"d">',
        '<b c="d"{}e="f">',
    ],
)
def test_tag_whitespace_is_ascii_only(tag, space):
    """Only space, tab and line endings separate the parts of a tag
    (as in markdown-it 15.1.0), so the text is not raw html."""
    tag = tag.format(space)
    md = MarkdownIt("commonmark")
    assert md.render(f"a {tag} e") == f"<p>a {escapeHtml(tag)} e</p>\n"
    # nor does it start an html block (type 7)
    assert md.render(f"{tag}\n\n*x*") == (
        f"<p>{escapeHtml(tag)}</p>\n<p><em>x</em></p>\n"
    )


@pytest.mark.parametrize("space", [" ", "\t", "\n"])
def test_tag_ascii_whitespace_still_separates(space):
    """Control: ASCII whitespace still makes a tag."""
    tag = f'<b{space}c="d"{space}e{space}/>'
    md = MarkdownIt("commonmark")
    assert md.render(f"a {tag} e") == f"<p>a {tag} e</p>\n"
    if space != "\n":  # a type 7 html block start must fit on one line
        assert md.render(f"{tag}\n\n*x*") == f"{tag}\n<p><em>x</em></p>\n"
