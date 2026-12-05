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
def test_is_valid_entity_code_invalid(code: int) -> None:
    assert not isValidEntityCode(code)


@pytest.mark.parametrize("code", [0x41, 0x0A, 0x20, 0x10FFFD])
def test_is_valid_entity_code_valid(code: int) -> None:
    assert isValidEntityCode(code)


def test_array_replace_at() -> None:
    assert arrayReplaceAt([1, 2, 3], 1, ["a", "b"]) == [1, "a", "b", 3]
    assert arrayReplaceAt([1, 2, 3], 0, []) == [2, 3]


def test_strip_escape() -> None:
    assert stripEscape(r"\*not emphasised\*") == "*not emphasised*"


def test_is_white_space_unicode_space_separators() -> None:
    assert isWhiteSpace(0x2000)  # en quad
    assert isWhiteSpace(0x200A)  # hair space
    assert not isWhiteSpace(0x200B)  # zero width space is not a separator


def test_unescape_all_decimal_entity() -> None:
    assert unescapeAll("&#35;") == "#"
    assert unescapeAll("&#x23;") == "#"
  
