from markdown_it import MarkdownIt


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


def test_reference_label_over_setext_underline_is_heading() -> None:
    md = MarkdownIt("commonmark")
    assert md.render("[TODO]:\n===\n") == "<h1>[TODO]:</h1>\n"
    assert md.render("[r]:\n=\n\n[r]\n") == "<h1>[r]:</h1>\n<p>[r]</p>\n"
    assert md.render("[r]:\n--\n\n[r]\n") == "<h2>[r]:</h2>\n<p>[r]</p>\n"
    # A destination on the following line is still a definition.
    assert md.render("[r]:\n/u\n\n[r]\n") == '<p><a href="/u">r</a></p>\n'
