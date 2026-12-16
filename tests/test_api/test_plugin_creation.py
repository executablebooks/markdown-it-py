"""Test basic plugin creation functionality:
that they can be added and are called correctly
"""

from collections.abc import Sequence
from functools import partial
import warnings

from markdown_it import MarkdownIt
from markdown_it.renderer import RendererProtocol
from markdown_it.token import Token
from markdown_it.utils import EnvType, OptionsDict


def inline_rule(state, silent):
    print("plugin called")
    return False


def test_inline_after(capsys):
    def _plugin(_md: MarkdownIt) -> None:
        _md.inline.ruler.after("text", "new_rule", inline_rule)

    MarkdownIt().use(_plugin).parse("[")
    assert "plugin called" in capsys.readouterr().out


def test_inline_before(capsys):
    def _plugin(_md: MarkdownIt) -> None:
        _md.inline.ruler.before("text", "new_rule", inline_rule)

    MarkdownIt().use(_plugin).parse("a")
    assert "plugin called" in capsys.readouterr().out


def test_inline_at(capsys):
    def _plugin(_md: MarkdownIt) -> None:
        _md.inline.ruler.at("text", inline_rule)

    MarkdownIt().use(_plugin).parse("a")
    assert "plugin called" in capsys.readouterr().out


def block_rule(state, startLine, endLine, silent):
    print("plugin called")
    return False


def test_block_after(capsys):
    def _plugin(_md: MarkdownIt) -> None:
        _md.block.ruler.after("hr", "new_rule", block_rule)

    MarkdownIt().use(_plugin).parse("a")
    assert "plugin called" in capsys.readouterr().out


def test_block_before(capsys):
    def _plugin(_md: MarkdownIt) -> None:
        _md.block.ruler.before("hr", "new_rule", block_rule)

    MarkdownIt().use(_plugin).parse("a")
    assert "plugin called" in capsys.readouterr().out


def test_block_at(capsys):
    def _plugin(_md: MarkdownIt) -> None:
        _md.block.ruler.at("hr", block_rule)

    MarkdownIt().use(_plugin).parse("a")
    assert "plugin called" in capsys.readouterr().out


def core_rule(state):
    print("plugin called")


def test_core_after(capsys):
    def _plugin(_md: MarkdownIt) -> None:
        _md.core.ruler.after("normalize", "new_rule", core_rule)

    MarkdownIt().use(_plugin).parse("a")
    assert "plugin called" in capsys.readouterr().out


def test_core_before(capsys):
    def _plugin(_md: MarkdownIt) -> None:
        _md.core.ruler.before("normalize", "new_rule", core_rule)

    MarkdownIt().use(_plugin).parse("a")
    assert "plugin called" in capsys.readouterr().out


def test_core_at(capsys):
    def _plugin(_md: MarkdownIt) -> None:
        _md.core.ruler.at("normalize", core_rule)

    MarkdownIt().use(_plugin).parse("a")
    assert "plugin called" in capsys.readouterr().out


def test_add_terminator_char():
    """Test that add_terminator_char stops the text rule on a new character."""
    hit_positions = []

    def w_rule(state, silent):
        if state.src[state.pos] != "w":
            return False
        hit_positions.append(state.pos)
        state.pos += 1
        return True

    def _plugin(_md: MarkdownIt) -> None:
        _md.inline.add_terminator_char("w")
        _md.inline.ruler.before("text", "w_rule", w_rule)

    md = MarkdownIt().use(_plugin)

    # Without the terminator 'w' would be consumed as plain text;
    # with it the rule fires exactly for the 'w' at position 1 in "awb".
    md.render("awb")
    assert hit_positions == [1]


def test_add_terminator_char_idempotent():
    """add_terminator_char with an already-present char should not rebuild the regex."""
    md = MarkdownIt()
    original_re = md.inline.terminator_re

    # '\n' is already in the default set – adding it again must not rebuild
    md.inline.add_terminator_char("\n")
    assert md.inline.terminator_re is original_re


def test_add_terminator_char_rebuilds():
    """add_terminator_char with a new char should rebuild the regex."""
    md = MarkdownIt()
    original_re = md.inline.terminator_re

    md.inline.add_terminator_char("w")
    assert md.inline.terminator_re is not original_re
    assert "w" in md.inline._extra_terminator_chars


def test_add_render_rule_partial() -> None:
    """Bind the renderer after any arguments pre-bound by functools.partial."""
    md = MarkdownIt()

    def render_open(
        css_class: str,
        renderer: RendererProtocol,
        tokens: Sequence[Token],
        idx: int,
        options: OptionsDict,
        env: EnvType,
    ) -> str:
        assert renderer is md.renderer
        assert tokens[idx].type == "em_open"
        return f'<em class="{css_class}">'

    # Python 3.13's partial.__get__ warns and leaves the partial unbound
    with warnings.catch_warnings():
        warnings.simplefilter("error", FutureWarning)
        md.add_render_rule("em_open", partial(render_open, "custom"))
    assert md.render("*a*") == '<p><em class="custom">a</em></p>\n'


def test_add_render_rule_callable_object() -> None:
    """Bind the renderer to a callable object that is not a descriptor."""
    md = MarkdownIt()

    class RenderOpen:
        def __call__(
            self,
            renderer: RendererProtocol,
            tokens: Sequence[Token],
            idx: int,
            options: OptionsDict,
            env: EnvType,
        ) -> str:
            assert renderer is md.renderer
            assert tokens[idx].type == "em_open"
            return '<em class="object">'

    md.add_render_rule("em_open", RenderOpen())
    assert md.render("*a*") == '<p><em class="object">a</em></p>\n'


def test_add_render_rule_bound_method() -> None:
    """A bound method is called with the token arguments only, as before.

    Python 3.11 and 3.12 rebind it to the renderer, so only the arguments are checked.
    """
    md = MarkdownIt()

    class Rules:
        def em_open(
            self,
            tokens: Sequence[Token],
            idx: int,
            options: OptionsDict,
            env: EnvType,
        ) -> str:
            assert tokens[idx].type == "em_open"
            return '<em class="method">'

    md.add_render_rule("em_open", Rules().em_open)
    assert md.render("*a*") == '<p><em class="method">a</em></p>\n'
