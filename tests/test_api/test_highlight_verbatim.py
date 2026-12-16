import pytest

from markdown_it import MarkdownIt
from markdown_it.rules_core import StateCore


@pytest.mark.parametrize("preset", ["commonmark", "js-default", "zero"])
@pytest.mark.parametrize("ending", ["", "\n"], ids=["no-newline", "newline"])
def test_highlight_verbatim_preserves_complete_html(preset, ending):
    """A complete highlighter block keeps its wrapper and exact line endings."""
    rendered: str = '<div class="highlight"><pre>highlighted</pre></div>' + ending

    def highlight(content: str, language: str, attrs: str) -> str:
        assert (content, language, attrs) == ("<unsafe>\n", "python", "extra")
        return rendered

    parser = MarkdownIt(preset, {"highlight": highlight, "highlight_verbatim": True})
    parser.enable("fence")
    assert parser.render("```python extra\n<unsafe>\n```\n") == rendered


@pytest.mark.parametrize("highlight", [None, lambda *_: ""], ids=["none", "empty"])
@pytest.mark.parametrize("verbatim", [False, True])
def test_empty_highlight_keeps_escaped_fallback(highlight, verbatim):
    """No highlighter result still gets the ordinary escaped code wrapper."""
    parser = MarkdownIt(
        "commonmark", {"highlight": highlight, "highlight_verbatim": verbatim}
    )
    assert parser.render("```py\n<unsafe>\n```\n") == (
        '<pre><code class="language-py">&lt;unsafe&gt;\n</code></pre>\n'
    )


@pytest.mark.parametrize(
    ("highlighted", "expected"),
    [
        (
            "<div>code</div>",
            '<pre><code class="language-py"><div>code</div></code></pre>\n',
        ),
        ("<pre>code</pre>", "<pre>code</pre>\n"),
    ],
    ids=["div", "pre"],
)
def test_default_highlighter_wrapping_is_unchanged(highlighted, expected):
    """The opt-in setting leaves the existing wrapper heuristic intact."""
    parser = MarkdownIt("commonmark", {"highlight": lambda *_: highlighted})
    source = "```py\ncode\n```\n"
    assert parser.render(source) == expected
    parser.options["highlight_verbatim"] = True
    assert parser.render(source) == highlighted


def test_highlight_verbatim_ignores_token_attrs() -> None:
    """Attributes a plugin sets on the fence token are not applied (as documented)."""

    def add_attrs(state: StateCore) -> None:
        for token in state.tokens:
            if token.type == "fence":
                token.attrSet("id", "myid")

    parser = MarkdownIt(
        "commonmark",
        {"highlight": lambda *_: "<div>code</div>", "highlight_verbatim": True},
    )
    parser.core.ruler.push("add_attrs", add_attrs)
    source = "```py\ncode\n```\n"
    assert parser.render(source) == "<div>code</div>"
    parser.options["highlight_verbatim"] = False
    assert parser.render(source) == (
        '<pre><code id="myid" class="language-py"><div>code</div></code></pre>\n'
    )
