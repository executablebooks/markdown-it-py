import pytest

from markdown_it.common.utils import (
    arrayReplaceAt,
    isValidEntityCode,
    isWhiteSpace,
    stripEscape,
    unescapeAll,
)


@pytest.mark.parametrize(
    "code",
    [
        0xFDD0,  # never used range start
        0xFDEF,  # never used range end
        0xFFFE,  # ends in FFFE
        0x1FFFF,  # ends in FFFF
        0x0B,  # vertical tab
        0x0E,  # control range start
        0x1F,  # control range end
        0x7F,  # DEL range start
        0x9F,  # DEL range end
    ],
)
def test_is_valid_entity_code_invalid(code):
    assert not isValidEntityCode(code)


@pytest.mark.parametrize("code", [0x41, 0x0A, 0x20, 0x10FFFD])
def test_is_valid_entity_code_valid(code):
    assert isValidEntityCode(code)


def test_array_replace_at() -> None:
    assert arrayReplaceAt([1, 2, 3], 1, [7, 8]) == [1, 7, 8, 3]
    nothing: list[int] = []
    assert arrayReplaceAt([1, 2, 3], 0, nothing) == [2, 3]


def test_strip_escape() -> None:
    assert stripEscape(r"\*not emphasised\*") == "*not emphasised*"


def test_is_white_space_unicode_space_separators() -> None:
    assert isWhiteSpace(0x2000)  # en quad
    assert isWhiteSpace(0x200A)  # hair space
    assert not isWhiteSpace(0x200B)  # zero width space is not a separator


def test_unescape_all_decimal_entity() -> None:
    assert unescapeAll("&#35;") == "#"
    assert unescapeAll("&#x23;") == "#"


@pytest.mark.parametrize(
    "entity",
    [
        "&#0;",  # U+0000
        "&#xD800;",  # surrogate
        "&#1114112;",  # above U+10FFFF, seven decimal digits
        "&#x110000;",  # above U+10FFFF, six hex digits
        "&#x1F;",  # control code
    ],
)
def test_unescape_all_invalid_numeric_entity(entity: str) -> None:
    """Invalid numeric references become U+FFFD, as in inline text.

    CommonMark: "Invalid Unicode code points will be replaced by the
    REPLACEMENT CHARACTER (U+FFFD). For security reasons, the code point
    U+0000 will also be replaced by U+FFFD", and entity references are
    recognized in link destinations, link titles and fence info strings,
    which are unescaped through `unescapeAll`.
    """
    assert unescapeAll(entity) == "\ufffd"


@pytest.mark.parametrize(
    "entity",
    [
        "&#87654321;",  # eight decimal digits: not a numeric reference
        "&#x1234567;",  # seven hex digits: not a numeric reference
        "&#00000065;",  # overlong, though the code point itself is valid
        "&#x0000041;",  # overlong hex, valid code point
        "&MadeUpEntity;",  # unknown named entity
    ],
)
def test_unescape_all_non_entity_stays_literal(entity: str) -> None:
    assert unescapeAll(entity) == entity
