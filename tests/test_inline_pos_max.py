"""Regression tests verifying inline rules respect ``state.posMax``."""

import pytest

from markdown_it import MarkdownIt
from markdown_it.rules_inline import entity, html_inline, text
from markdown_it.rules_inline.state_inline import StateInline


@pytest.mark.parametrize("silent", [False, True])
def test_text_rule_stops_at_pos_max(silent: bool) -> None:
    """``text`` must not scan past ``state.posMax`` when a terminator follows."""
    md = MarkdownIt("commonmark")
    state = StateInline("hello world! tail", md, {}, [])
    state.posMax = 5

    assert text(state, silent) is True
    assert state.pos == 5
    assert state.pending == ("" if silent else "hello")


def test_text_tokenize_respects_pos_max() -> None:
    md = MarkdownIt("commonmark")
    state = StateInline("hello world! tail", md, {}, [])
    state.posMax = 5

    md.inline.tokenize(state)

    assert state.pos == 5
    assert [(t.type, t.content) for t in state.tokens] == [("text", "hello")]


@pytest.mark.parametrize(
    ("src", "pos_max"),
    [
        ("&#65; rest", 4),
        ("&#x41; rest", 5),
        ("&amp; rest", 4),
    ],
)
@pytest.mark.parametrize("silent", [False, True])
def test_entity_rule_does_not_match_past_pos_max(
    src: str, pos_max: int, silent: bool
) -> None:
    md = MarkdownIt("commonmark")
    state = StateInline(src, md, {}, [])
    state.posMax = pos_max

    assert entity(state, silent) is False
    assert state.pos == 0
    assert state.tokens == []


@pytest.mark.parametrize(
    ("src", "pos_max", "expected"),
    [
        ("&#65; rest", 5, "A"),
        ("&#x41; rest", 6, "A"),
        ("&amp; rest", 5, "&"),
    ],
)
def test_entity_rule_matches_up_to_pos_max(
    src: str, pos_max: int, expected: str
) -> None:
    md = MarkdownIt("commonmark")
    state = StateInline(src, md, {}, [])
    state.posMax = pos_max

    assert entity(state, False) is True
    assert state.pos == pos_max
    assert [(t.type, t.content) for t in state.tokens] == [("text_special", expected)]


@pytest.mark.parametrize(
    ("src", "pos_max"),
    [
        ("<ab> rest", 3),
        ("</a> rest", 3),
        ("<a href='x'> rest", 11),
        ("<!--> rest", 4),
        ("<!--> -->", 4),
        ("<!---> rest", 5),
        ("<!--x--> rest", 7),
        ("<?pi?> rest", 5),
        ("<!D> rest", 3),
        ("<![CDATA[x]]> rest", 12),
    ],
)
@pytest.mark.parametrize("silent", [False, True])
def test_html_inline_rule_does_not_match_past_pos_max(
    src: str, pos_max: int, silent: bool
) -> None:
    md = MarkdownIt("commonmark")
    state = StateInline(src, md, {}, [])
    state.posMax = pos_max
    state.linkLevel = 1

    assert html_inline(state, silent) is False
    assert state.pos == 0
    assert state.tokens == []
    assert state.linkLevel == 1


@pytest.mark.parametrize(
    ("src", "pos_max", "expected"),
    [
        ("<ab> rest", 4, "<ab>"),
        ("</a> rest", 4, "</a>"),
        ("<!--> rest", 5, "<!-->"),
        ("<!---> rest", 6, "<!--->"),
        ("<!--x--> rest", 8, "<!--x-->"),
        ("<?pi?> rest", 6, "<?pi?>"),
        ("<!D> rest", 4, "<!D>"),
        ("<![CDATA[x]]> rest", 13, "<![CDATA[x]]>"),
    ],
)
def test_html_inline_rule_matches_up_to_pos_max(
    src: str, pos_max: int, expected: str
) -> None:
    md = MarkdownIt("commonmark")
    state = StateInline(src, md, {}, [])
    state.posMax = pos_max

    assert html_inline(state, False) is True
    assert state.pos == pos_max
    assert [(t.type, t.content) for t in state.tokens] == [("html_inline", expected)]


@pytest.mark.parametrize(
    ("src", "expected"),
    [
        # `)` is not a terminator, so `text` would otherwise scan to `!` past `posMax`.
        ("(hello world)!", "<p><span>hello world</span>!</p>\n"),
        # `;` closes the span, so `entity` must not consume `&amp;` across it.
        ("@&amp; rest", "<p><span>&amp;amp</span> rest</p>\n"),
        # `-->` is outside the span, so `html_inline` must not match across `)`.
        ("(a <!--)-->", "<p><span>a &lt;!--</span>--&gt;</p>\n"),
    ],
)
def test_custom_span_rule_lowering_pos_max(src: str, expected: str) -> None:
    """An inline plugin lowering ``state.posMax`` must not leak past the boundary."""

    def paren_span(state: StateInline, silent: bool) -> bool:
        if state.src[state.pos] != "(":
            return False
        close = state.src.find(")", state.pos + 1, state.posMax)
        if close == -1:
            return False
        if not silent:
            old_max = state.posMax
            state.push("span_open", "span", 1)
            state.pos += 1
            state.posMax = close
            state.md.inline.tokenize(state)
            state.push("span_close", "span", -1)
            state.posMax = old_max
        state.pos = close + 1
        return True

    def semi_span(state: StateInline, silent: bool) -> bool:
        if state.src[state.pos] != "@":
            return False
        close = state.src.find(";", state.pos + 1, state.posMax)
        if close == -1:
            return False
        if not silent:
            old_max = state.posMax
            state.push("span_open", "span", 1)
            state.pos += 1
            state.posMax = close
            state.md.inline.tokenize(state)
            state.push("span_close", "span", -1)
            state.posMax = old_max
        state.pos = close + 1
        return True

    md = MarkdownIt("commonmark")
    md.inline.add_terminator_char("(")
    md.inline.ruler.before("text", "paren_span", paren_span)
    md.inline.ruler.before("text", "semi_span", semi_span)

    assert md.render(src) == expected
