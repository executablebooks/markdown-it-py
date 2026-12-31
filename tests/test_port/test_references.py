import pytest

from markdown_it import MarkdownIt
from markdown_it.utils import EnvType


def test_ref_definitions():
    md = MarkdownIt()
    src = "[a]: abc\n\n[b]: xyz\n\n[b]: ijk"
    env = {}  # type: ignore
    tokens = md.parse(src, env)
    assert tokens == []
    assert env == {
        "references": {
            "A": {"title": "", "href": "abc", "map": [0, 1]},
            "B": {"title": "", "href": "xyz", "map": [2, 3]},
        },
        "duplicate_refs": [{"href": "ijk", "label": "B", "map": [4, 5], "title": ""}],
    }


def test_use_existing_env(data_regression):
    md = MarkdownIt()
    src = "[a]\n\n[c]: ijk"
    env = {
        "references": {
            "A": {"title": "", "href": "abc", "map": [0, 1]},
            "B": {"title": "", "href": "xyz", "map": [2, 3]},
        }
    }
    tokens = md.parse(src, env)
    data_regression.check([token.as_dict() for token in tokens])
    assert env == {
        "references": {
            "A": {"title": "", "href": "abc", "map": [0, 1]},
            "B": {"title": "", "href": "xyz", "map": [2, 3]},
            "C": {"title": "", "href": "ijk", "map": [2, 3]},
        }
    }


def test_store_labels(data_regression):
    md = MarkdownIt()
    md.options["store_labels"] = True
    src = "[a]\n\n![a]\n\n[a]: ijk"
    tokens = md.parse(src)
    data_regression.check([token.as_dict() for token in tokens])


def test_inline_definitions(data_regression):
    md = MarkdownIt()
    md.options["inline_definitions"] = True
    src = '[a]: url "title"\n- [a]: url "title"'
    tokens = md.parse(src)
    data_regression.check([token.as_dict() for token in tokens])


def test_multiline_reference_title_requires_whitespace() -> None:
    """A title glued to its destination leaves both lines in the paragraph."""
    md = MarkdownIt()
    src = '[guide]\n\n[guide]: <guide.md>"First line\nsecond line"\n'
    env: dict[str, object] = {}
    tokens = md.parse(src, env)
    assert [token.map for token in tokens if token.type == "paragraph_open"] == [
        [0, 1],
        [2, 4],
    ]
    assert "references" not in env


def test_reference_title_continued_on_next_line_requires_whitespace() -> None:
    """Upstream markdown-it's misc test of the same fix (markdown-it 15.0.3).

    ``js-default`` matches upstream's ``markdownit()``, which has html off.
    """
    md = MarkdownIt("js-default")
    assert md.render('- [ref]: <url>"open\n  close"') == (
        "<ul>\n<li>[ref]: &lt;url&gt;&quot;open\nclose&quot;</li>\n</ul>\n"
    )
    assert md.render('[ref]: <url> "open\nclose"\n\n[ref]') == (
        '<p><a href="url" title="open\nclose">ref</a></p>\n'
    )


def test_reference_budget_is_shared_across_links_images_and_paragraphs():
    """Port of the reference-expansion limit in markdown-it 15.1.0 (``543f474``).

    Each ``[a]`` costs 49,999 characters of the 100,000 a short document gets,
    so the nested link and image use it up and only the cheap ``[b]`` is left
    with room; the second ``[b]`` falls back to literal text.  The budget is a
    parsing detail, so it is gone again by the time ``render`` returns.
    """
    title = "x" * 49_997
    src = f'[a]: /a "{title}"\n[b]: /b\n\n[![a]][a]\n\n[a] ![a] [b] [b]'
    env: EnvType = {}
    html = MarkdownIt().render(src, env).replace(title, "...")
    assert html == (
        '<p><a href="/a" title="..."><img src="/a" alt="a" title="..." /></a></p>\n'
        '<p>[a] ![a] <a href="/b">b</a> [b]</p>\n'
    )
    assert set(env) == {"references"}


@pytest.mark.parametrize(
    ("source", "expanded"),
    [
        pytest.param("[a]", False, id="short-source"),
        pytest.param("[a]" + "x" * 120_000, True, id="long-source"),
    ],
)
def test_reference_budget_follows_the_source_length(source, expanded):
    """A destination longer than the 100,000 floor still expands in a document
    at least as long as itself, so no input shrinks its own output."""
    href = "/" + "x" * 109_999
    env: EnvType = {"references": {"A": {"title": "", "href": href, "map": [0, 1]}}}
    assert (f'href="{href}"' in MarkdownIt().render(source, env)) is expanded
    assert set(env) == {"references"}


@pytest.mark.timeout(10)
def test_repeated_reference_does_not_expand_into_quadratic_output():
    """A 55 KiB document of references to one 50 KB destination used to render
    into 48 MiB of HTML, and twice the references cost four times the work."""
    url = "/" + "a" * 50_000
    src = f"[a]: {url}\n\n" + "[a]" * 2_000
    opening = f'<p><a href="{url}">a</a>'
    html = MarkdownIt().render(src)
    assert html.count(opening) == 1
    assert html.count("[a]") == 1_998
    assert len(html) == len(opening) + 3 * 1_998 + len("</p>\n")
