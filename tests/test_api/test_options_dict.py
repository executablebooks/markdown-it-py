"""Tests for the backwards-compatible ``OptionsDict`` mapping."""

from __future__ import annotations

from markdown_it.utils import OptionsDict, OptionsType


def make_options() -> OptionsType:
    return {
        "maxNesting": 100,
        "html": True,
        "linkify": False,
        "typographer": False,
        "quotes": "\u201c\u201d\u2018\u2019",
        "xhtmlOut": False,
        "breaks": False,
        "langPrefix": "language-",
        "highlight": None,
    }


def test_attribute_access_reads_options() -> None:
    options = OptionsDict(make_options())
    assert options.maxNesting == 100
    assert options.html is True
    assert options.linkify is False
    assert options.typographer is False
    assert options.quotes == "\u201c\u201d\u2018\u2019"
    assert options.xhtmlOut is False
    assert options.breaks is False
    assert options.langPrefix == "language-"
    assert options.highlight is None


def test_attribute_access_writes_options() -> None:
    options = OptionsDict(make_options())

    def highlight(content: str, lang: str, attrs: str) -> str:
        return content

    options.maxNesting = 10
    options.html = False
    options.linkify = True
    options.typographer = True
    options.quotes = "\u00ab\u00bb"
    options.xhtmlOut = True
    options.breaks = True
    options.langPrefix = "lang-"
    options.highlight = highlight

    assert options["maxNesting"] == 10
    assert options["html"] is False
    assert options["linkify"] is True
    assert options["typographer"] is True
    assert options["quotes"] == "\u00ab\u00bb"
    assert options["xhtmlOut"] is True
    assert options["breaks"] is True
    assert options["langPrefix"] == "lang-"
    assert options["highlight"] is highlight


def test_mapping_interface() -> None:
    raw = make_options()
    options = OptionsDict(raw)

    assert len(options) == len(raw)
    assert list(options) == list(raw)
    assert options["html"] is True

    options["html"] = False
    assert options.html is False

    del options["html"]
    assert "html" not in options
    assert len(options) == len(raw) - 1

    expected = dict(raw)
    del expected["html"]
    assert repr(options) == repr(expected)
    assert str(options) == str(expected)


def test_options_are_copied_on_construction() -> None:
    raw = make_options()
    options = OptionsDict(raw)

    raw["html"] = False
    options.breaks = True

    assert options.html is True
    assert raw["breaks"] is False
