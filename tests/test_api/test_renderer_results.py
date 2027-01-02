"""How the renderer combines the strings returned by its rules."""

from types import MethodType

import pytest

from markdown_it import MarkdownIt
from markdown_it.renderer import RendererHTML
from markdown_it.token import Token


def _renderer_with(values):
    """A renderer whose ``custom`` rule returns ``values[idx]`` for token ``idx``."""
    renderer = RendererHTML()
    renderer.rules["custom"] = MethodType(
        lambda self, tokens, idx, opts, env: values[idx], renderer
    )
    return renderer, [Token("custom", "", 0) for _ in values]


class Wrapped(str):
    """A ``str`` subclass whose overloaded addition must not be used."""

    def __radd__(self, other):
        raise AssertionError("not called")

    __add__ = __radd__


@pytest.mark.parametrize("method", ["render", "renderInline"])
def test_render_rule_results_are_joined_into_a_plain_str(method):
    # The fragments are joined in order, and the result is a plain ``str``
    # even when a rule returns a ``str`` subclass (overloaded addition is not used).
    renderer, tokens = _renderer_with(["a", Wrapped("b"), "c"])
    result = getattr(renderer, method)(tokens, MarkdownIt().options, {})
    assert type(result) is str
    assert result == "abc"


@pytest.mark.parametrize("method", ["render", "renderInline"])
def test_render_rule_invalid_result_raises(method):
    renderer, tokens = _renderer_with(["first", None, "third"])
    with pytest.raises(TypeError):
        getattr(renderer, method)(tokens, MarkdownIt().options, {})


def test_render_inline_as_text_is_joined_into_a_plain_str():
    # Image ``alt`` text is collected the same way: joined in order into a plain
    # ``str``, without using a ``str`` subclass's overloaded addition.
    def text(content):
        token = Token("text", "", 0)
        token.content = content
        return token

    tokens = [text("y"), Token("softbreak", "br", 0), text(Wrapped("x"))]
    result = RendererHTML().renderInlineAsText(tokens, MarkdownIt().options, {})
    assert type(result) is str
    assert result == "y\nx"


def test_renderer_subclass_property_is_not_evaluated_on_init():
    """Collecting the rules must not evaluate unrelated subclass attributes."""

    class PropertyRenderer(RendererHTML):
        @property
        def not_set_up_yet(self):
            raise RuntimeError("property evaluated during construction")

        def strong_open(self, tokens, idx, options, env):
            return "<b>"

    md = MarkdownIt(renderer_cls=PropertyRenderer)
    assert md.render("**x**") == "<p><b>x</strong></p>\n"


def test_renderer_subclass_staticmethod_rule_is_used():
    """A rule defined as a ``staticmethod`` is collected like a plain method."""

    class StaticRenderer(RendererHTML):
        @staticmethod
        def strong_open(tokens, idx, options, env):
            return "<b>"

    md = MarkdownIt(renderer_cls=StaticRenderer)
    assert md.render("**x**") == "<p><b>x</strong></p>\n"


def test_renderer_subclass_bound_method_rule_is_used():
    """A rule assigned in the class body as another object's bound method
    is collected, as it was by ``inspect.getmembers(self, ismethod)``."""

    class Helper:
        def image(self, tokens, idx, options, env):
            return "<helper-image>"

    class BoundRenderer(RendererHTML):
        image = Helper().image

    md = MarkdownIt(renderer_cls=BoundRenderer)
    assert md.render("![a](b.png)") == "<p><helper-image></p>\n"


def test_renderer_instance_attribute_shadows_class_rule():
    """A non-callable instance attribute shadowing a class-body rule leaves
    the token to ``renderToken``, rather than entering ``rules``."""

    class ShadowRenderer(RendererHTML):
        def image(self, tokens, idx, options, env):
            return "<class-image>"

        def __init__(self, parser=None):
            self.image = None  # type: ignore[method-assign,assignment]
            super().__init__(parser)

    md = MarkdownIt(renderer_cls=ShadowRenderer)
    assert md.render("![a](b.png)") == '<p><img src="b.png" alt="" /></p>\n'
