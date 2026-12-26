from markdown_it.common.utils import charCodeAt, charStrAt


def test_negative_character_index():
    for pos in (-1, -3, 3):
        assert charCodeAt("abc", pos) is None
        assert charStrAt("abc", pos) is None
    assert charCodeAt("abc", 0) == ord("a")
    assert charStrAt("abc", 0) == "a"
