from itertools import product

import pytest

from markdown_it import MarkdownIt
from markdown_it.common.utils import normalizeReference
from markdown_it.utils import EnvType


@pytest.mark.parametrize(
    ("label", "expected_key"),
    [
        pytest.param("a" * 999, "A" * 999, id="ascii-999"),
        pytest.param("a" * 1000, None, id="ascii-1000"),
        pytest.param("😀" * 999, "😀" * 999, id="astral-999"),
        pytest.param("😀" * 1000, None, id="astral-1000"),
        pytest.param("ß" * 999, "SS" * 999, id="casefold-999"),
        pytest.param("ß" * 1000, None, id="casefold-1000"),
        pytest.param(r"\]" * 499 + "a", r"\]" * 499 + "A", id="escaped-999"),
        pytest.param(r"\]" * 500, None, id="escaped-1000"),
        pytest.param(
            "a" * 498 + "\n" + "b" * 500,
            "A" * 498 + " " + "B" * 500,
            id="multiline-999",
        ),
        pytest.param("a" * 499 + "\n" + "b" * 500, None, id="multiline-1000"),
        pytest.param("a" + " " * 998, "A", id="whitespace-999"),
        pytest.param("a" + " " * 999, None, id="whitespace-1000"),
    ],
)
def test_reference_label_codepoint_limit(label, expected_key):
    """Count raw Unicode code points, before case or whitespace normalization."""
    source = f"[{label}]: /target\n"
    env: EnvType = {}
    tokens = MarkdownIt().parse(source, env)
    if expected_key is None:
        assert env == {}
        assert [token.type for token in tokens] == [
            "paragraph_open",
            "inline",
            "paragraph_close",
        ]
        assert tokens[1].content == source[:-1]
    else:
        assert tokens == []
        assert env == {
            "references": {
                expected_key: {
                    "title": "",
                    "href": "/target",
                    "map": [0, label.count("\n") + 1],
                }
            }
        }


@pytest.mark.parametrize("inline_definitions", [False, True])
@pytest.mark.parametrize("prefix", ["", "> ", "- "])
@pytest.mark.parametrize("length", [999, 1000])
def test_reference_label_limit_in_containers(prefix, length, inline_definitions):
    """The same boundary applies inside lists and blockquotes, with source maps."""
    md = MarkdownIt("commonmark", {"inline_definitions": inline_definitions})
    env: EnvType = {}
    tokens = md.parse(f"{prefix}[{'a' * length}]: /target\n", env)
    accepted = length == 999
    assert bool(env.get("references")) is accepted
    definitions = [token for token in tokens if token.type == "definition"]
    assert len(definitions) == int(accepted and inline_definitions)
    if accepted:
        assert env["references"]["A" * length]["map"] == [0, 1]
    if definitions:
        assert definitions[0].map == [0, 1]


@pytest.mark.parametrize("inline_definitions", [False, True])
def test_oversized_label_does_not_create_duplicate_reference(inline_definitions):
    """An invalid long label must not affect later definitions or duplicate maps."""
    oversized = "ok" + " " * 998
    source = (
        f"[ok]: /first\n\n[{oversized}]: /discard\n\n"
        "[ok]: /second\n\n[short]: /last\n\n[ok] [short]\n"
    )
    md = MarkdownIt("commonmark", {"inline_definitions": inline_definitions})
    env: EnvType = {}
    tokens = md.parse(source, env)
    assert env == {
        "references": {
            "OK": {"title": "", "href": "/first", "map": [0, 1]},
            "SHORT": {"title": "", "href": "/last", "map": [6, 7]},
        },
        "duplicate_refs": [
            {"title": "", "href": "/second", "label": "OK", "map": [4, 5]}
        ],
    }
    assert any(token.content == f"[{oversized}]: /discard" for token in tokens)
    assert md.render(source).endswith(
        '<p><a href="/first">ok</a> <a href="/last">short</a></p>\n'
    )


def test_reference_label_limit_upstream():
    """Upstream markdown-it's misc test of the same limit (markdown-it 15.0.3).

    ``js-default`` matches upstream's ``markdownit()``.
    """
    md = MarkdownIt("js-default")
    env: EnvType = {}
    md.parse(f"[{'a' * 999}]: /url\n\n[{'b' * 1000}]: /url", env)
    assert list(env["references"]) == ["A" * 999]


@pytest.mark.parametrize("preset", ["commonmark", "js-default"])
def test_reference_labels_distinguish_dotless_i(preset: str) -> None:
    """Default Unicode case folding does not equate Turkish dotless i and i."""
    md = MarkdownIt(preset, {"xhtmlOut": True})
    source = (
        "[s\u0131k] [sik][] [plain][SIK] ![dotless][s\u0131k]\n\n"
        "[sik]: /plain\n[s\u0131k]: /dotless\n"
    )
    env: EnvType = {}
    assert md.render(source, env) == (
        '<p><a href="/dotless">s\u0131k</a> <a href="/plain">sik</a> '
        '<a href="/plain">plain</a> <img src="/dotless" alt="dotless" /></p>\n'
    )
    assert set(env["references"]) == {"SIK", "s\u0131k"}
    assert "duplicate_refs" not in env


@pytest.mark.parametrize(
    ("left", "right", "expected_key"),
    [
        ("I", "i", "I"),
        ("İ", "i\u0307", "I\u0307"),
        ("Straße", "STRASSE", "STRASSE"),
        ("oﬃce", "office", "OFFICE"),
        ("ΑΣ", "ας", "ΑΣ"),
        ("ᾀ", "ἀι", "ἈΙ"),
        ("\u13a0ꭰ", "ꭰ\u13a0", "\u13a0\u13a0"),
    ],
)
def test_reference_label_casefold_preserves_existing_keys(
    left: str, right: str, expected_key: str
) -> None:
    assert left.casefold() == right.casefold()
    assert normalizeReference(left) == normalizeReference(right) == expected_key


def test_reference_label_canonical_key_round_trips_through_casefold() -> None:
    # Include context-sensitive Greek sigma, expanding folds, Turkic i,
    # Cherokee, and combining characters, alone and in multi-character labels.
    alphabet = "aIi\u0131İßẞﬃΣ\u03c3ςἈᾀΩω\u13a0ꭰ\u0307"
    by_fold: dict[str, str] = {}
    for length in (1, 2, 3):
        for chars in product(alphabet, repeat=length):
            label = "".join(chars)
            folded = label.casefold()
            key = normalizeReference(label)
            assert key.casefold() == folded
            assert key == by_fold.setdefault(folded, key)
