import pytest

from markdown_it import MarkdownIt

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


def test_mailto_link_text():
    """The link text of a linkified email address shows the decoded host.

    markdown-it's `linkify` core rule only prepends `mailto:` before
    normalizing the text when the text does not already carry that scheme
    (`!/^mailto:/i.test(urlText)`); the prepend is what makes `mdurl` treat
    the part after `@` as a hostname, so that it gets punycode-decoded.
    """
    mdit = MarkdownIt(options_update={"linkify": True}).enable("linkify")

    # a bare address: the host is decoded for display
    assert (
        mdit.renderInline("foo@xn--e1afmkfd.com")
        == '<a href="mailto:foo@xn--e1afmkfd.com">foo@пример.com</a>'
    )
    assert (
        mdit.renderInline("mailto:foo@xn--e1afmkfd.com")
        == '<a href="mailto:foo@xn--e1afmkfd.com">mailto:foo@пример.com</a>'
    )

    # `MAILTO:` is not in `RECODE_HOSTNAME_FOR`, so its host is left alone
    assert (
        mdit.renderInline("MAILTO:foo@xn--e1afmkfd.com")
        == '<a href="MAILTO:foo@xn--e1afmkfd.com">MAILTO:foo@xn--e1afmkfd.com</a>'
    )
