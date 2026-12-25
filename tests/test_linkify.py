from collections.abc import Callable
import gc
import sys
import time

import pytest

from markdown_it import MarkdownIt
from markdown_it.rules_inline import StateInline
from markdown_it.rules_inline.linkify import linkify

pytest.importorskip("linkify_it")


def test_token_levels():
    mdit = MarkdownIt(options_update={"linkify": True}).enable("linkify")
    tokens = mdit.parse("www.python.org")
    inline = tokens[1]
    assert inline.type == "inline"
    assert inline.children
    link_open = inline.children[0]
    assert link_open.type == "link_open"
    link_text = inline.children[1]
    assert link_text.type == "text"
    link_close = inline.children[2]
    assert link_close.type == "link_close"

    # Assert that linkify tokens have correct nesting levels
    assert link_open.level == 0
    assert link_text.level == 1
    assert link_close.level == 0


@pytest.mark.parametrize(
    "src,expected",
    [
        # the scheme is read backwards from `://`, and must still be found
        ("http://a.com", '<a href="http://a.com">http://a.com</a>'),
        ("x http://a.com", 'x <a href="http://a.com">http://a.com</a>'),
        ("(http://a.com", '(<a href="http://a.com">http://a.com</a>'),
        # not a scheme: starts with a digit, or there is nothing before `://`
        ("0http://a.com", "0http://a.com"),
        ("://a.com", "://a.com"),
        # a run of scheme characters longer than any schema linkify-it knows
        ("abcdefghijkl://a.com", "abcdefghijkl://a.com"),
        ("a" * 50 + "://a.com", "a" * 50 + "://a.com"),
        # the scheme may not reach back past the start of the pending text
        ("`c`http://a.com", '<code>c</code><a href="http://a.com">http://a.com</a>'),
        # text before a link label does not change where the label ends: the
        # brackets alone decide, so the label ends at the last `]`
        ("abcde[http://x.com/[a]](u)", 'abcde<a href="u">http://x.com/[a]</a>'),
    ],
)
def test_scheme_backscan(src, expected):
    """The scheme before `://` is found (or rejected) as before."""
    md = MarkdownIt(options_update={"linkify": True}).enable("linkify")
    assert md.renderInline(src) == expected


def test_scheme_backscan_does_not_rescan_pending():
    """Each `://` must not rescan the whole pending text for its scheme.

    The scheme used to be matched with a `$`-anchored regex over the whole of
    `state.pending`, O(len(pending)) per `://`.  Here the pending text is long
    and the `://` come last, so the old code exceeds the suite's 10 s timeout,
    while the backscan reads a few characters per `://`.
    """
    md = MarkdownIt(options_update={"linkify": True}).enable("linkify")
    src = "ab " * 100_000 + "a://" * 3_000
    assert md.renderInline(src) == src


def _scaling(render: Callable[[str], object], unit: str, n: int, factor: int) -> float:
    """How much longer `unit * (factor * n)` takes to render than `unit * n`.

    Best of three CPU times for each size, alternating, with the garbage
    collector paused and any trace function (such as coverage's) removed:
    tracing inflates the per-link cost and hides a quadratic term.
    Linear time gives about `factor`, quadratic up to `factor**2`; the tests
    allow twice linear.
    """
    small_src, big_src = unit * n, unit * (factor * n)
    small = big = float("inf")
    gc_enabled = gc.isenabled()
    gc.disable()
    tracer = sys.gettrace()
    sys.settrace(None)
    try:
        for _ in range(3):
            start = time.process_time()
            render(small_src)
            small = min(small, time.process_time() - start)
            start = time.process_time()
            render(big_src)
            big = min(big, time.process_time() - start)
    finally:
        sys.settrace(tracer)
        if gc_enabled:
            gc.enable()
    return big / max(small, 1e-9)


def _core_linkify_only() -> MarkdownIt:
    """Linkify with the core rule alone, so it is the one that splits the text.

    With the inline rule on, a `http://` link is already a link token by the
    time the core rule runs, and the core rule has nothing to replace.
    """
    md = MarkdownIt(options_update={"linkify": True}).enable("linkify")
    md.inline.ruler.disable("linkify")
    return md


def test_many_linkified_text_tokens_are_not_quadratic():
    """Many separate text tokens with links in one block must not be quadratic.

    The core rule used to splice each match into the inline token's children
    with `arrayReplaceAt`, rebuilding the whole list every time, which is
    quadratic in the number of matches: 16 times the links took 65-87 times as
    long on CPython and 160-360 times on PyPy, against 16-20 times now.
    """
    md = _core_linkify_only()
    html = md.renderInline("*x* http://a.com " * 100)
    assert html.count('<a href="http://a.com">') == 100
    assert _scaling(md.renderInline, "*x* http://a.com ", 500, 16) < 32


def test_links_in_link_labels_are_not_quadratic():
    """A URL in a link label must not make linkify read the rest of the source.

    In the label lookahead the pending text is stale, so the backscan can find
    a short, unknown scheme such as `p`.  Handing that to linkify's
    `match_at_start` with the rest of the source costs its whole length on
    Python 3.10, where `re.search` with a `^` pattern tries every position:
    16 times the labels took 95-108 times as long there, against 14-21 now.
    """
    md = MarkdownIt(options_update={"linkify": True}).enable("linkify")
    assert md.renderInline("[x http://a.com](u) ") == (
        '<a href="u">x http://a.com</a> '
    )
    assert _scaling(md.renderInline, "[x http://a.com](u) ", 250, 16) < 32


@pytest.mark.parametrize("schema", ["git:", "git:/"])
def test_custom_schema_in_link_label(schema):
    """A custom schema is found, even one ending in `/`.

    The scheme is checked against linkify's schemas on the text up to and
    including `://`, so a schema such as `git:/` is still recognised and the URL
    is linked before emphasis can split it.  In a link label the brackets alone
    decide where the label ends.
    """
    md = MarkdownIt(options_update={"linkify": True}).enable("linkify")
    assert md.linkify is not None
    md.linkify.add(schema, {"validate": r"^[^\s\]]+"})
    assert md.renderInline("abcde git://host.com/_a_") == (
        'abcde <a href="git://host.com/_a_">git://host.com/_a_</a>'
    )
    assert md.renderInline("abcde[git://host.com/[a]](u)") == (
        'abcde<a href="u">git://host.com/[a]</a>'
    )


def test_linkify_keeps_token_order_across_several_text_tokens():
    """The single-pass rebuild must keep the children in source order, and
    leave the tokens it skips (markdown and html links) untouched."""
    md = _core_linkify_only()
    src = (
        "http://a.com *e* [t](http://b.com) "
        "<a href='http://c.com'>http://c.com</a> http://d.com"
    )
    children = md.parseInline(src)[0].children
    assert children is not None
    assert [(t.type, t.markup, t.level) for t in children] == [
        ("link_open", "linkify", 0),
        ("text", "", 1),
        ("link_close", "linkify", 0),
        ("text", "", 0),
        ("em_open", "*", 0),
        ("text", "", 1),
        ("em_close", "*", 0),
        ("text", "", 0),
        ("link_open", "", 0),
        ("text", "", 1),
        ("link_close", "", 0),
        ("text", "", 0),
        ("html_inline", "", 0),
        ("text", "", 0),
        ("html_inline", "", 0),
        ("text", "", 0),
        ("link_open", "linkify", 0),
        ("text", "", 1),
        ("link_close", "linkify", 0),
    ]
    assert [t.attrs.get("href") for t in children if t.type == "link_open"] == [
        "http://a.com",
        "http://b.com",
        "http://d.com",
    ]


@pytest.mark.parametrize(
    "scheme,prefix_length",
    [("http", 8), ("http", 9), ("https", 9), ("https", 10), ("ftp", 7), ("ftp", 8)],
)
@pytest.mark.parametrize(
    "source,expected",
    [
        ("{prefix}[{url}", "{prefix}[{link}"),
        ("{prefix}[{url}]", "{prefix}[{link}]"),
        (
            "{prefix}[{url}](https://example.org)",
            '{prefix}<a href="https://example.org">{url}</a>',
        ),
        (
            "{prefix}![{url}](image.png)",
            '{prefix}<img src="image.png" alt="{url}" />',
        ),
    ],
    ids=["unclosed", "closed", "link", "image"],
)
def test_linkify_in_link_label(scheme, prefix_length, source, expected):
    """Link-label lookahead must not stall on a stale pending scheme (#470)."""
    md = MarkdownIt("gfm-like")
    prefix = "a" * prefix_length
    url = f"{scheme}://s://"
    link = f'<a href="{scheme}://s">{scheme}://s</a>://'
    text = source.format(prefix=prefix, url=url)
    expected = expected.format(prefix=prefix, url=url, link=link)
    assert md.renderInline(text) == expected
    assert md.render(text) == f"<p>{expected}</p>\n"


@pytest.mark.parametrize("preset", ["commonmark", "gfm-like"])
def test_link_label_with_linkify_disabled(preset):
    """The progress check must not require linkifying ordinary label text."""
    md = MarkdownIt(preset, {"linkify": False})
    text = "abcdefgh[http://s://"
    assert md.renderInline(text) == text


@pytest.mark.parametrize("prefix", ["\N{LATIN SMALL LETTER LONG S}", "\N{KELVIN SIGN}"])
def test_linkify_scheme_is_ascii_only(prefix):
    """Letters that case-fold to ASCII are not scheme characters."""
    mdit = MarkdownIt(options_update={"linkify": True}).enable("linkify")
    assert mdit.render(f"{prefix}http://example.com") == (
        f'<p>{prefix}<a href="http://example.com">http://example.com</a></p>\n'
    )


def test_url_stops_at_pos_max():
    """A URL is not matched past the end of the range being tokenized.

    Plugins tokenize a part of the source by lowering `posMax`, such as the
    attrs plugin for `[text]{.class}` spans.
    """
    md = MarkdownIt(options_update={"linkify": True}).enable("linkify")
    src = "http://a.com/(x]y)"
    state = StateInline(src, md, {}, [])
    state.posMax = src.index("]")
    state.pos = src.index(":")
    state.pending = "http"
    assert linkify(state, False)
    assert state.pos <= state.posMax
    assert state.tokens[1].content == "http://a.com/"
