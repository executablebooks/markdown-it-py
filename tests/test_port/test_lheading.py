import pytest

from markdown_it import MarkdownIt
from markdown_it.rules_block.state_block import StateBlock


@pytest.mark.parametrize(
    ("src", "expected"),
    [
        ("foo\nbar", "root"),
        ("> foo\n> bar", "blockquote"),
        ("- foo\n  bar", "list"),
    ],
)
def test_lheading_restores_parent_type_when_unmatched(src: str, expected: str) -> None:
    """When lheading fails to match, state.parentType must return to oldParentType."""
    observed: list[str] = []

    def record_parent_type(
        state: StateBlock, start_line: int, end_line: int, silent: bool
    ) -> bool:
        observed.append(state.parentType)
        return False

    md = MarkdownIt("commonmark")
    md.block.ruler.before("paragraph", "record_parent_type", record_parent_type)
    md.parse(src)

    assert observed == [expected]


def test_lheading_does_not_leak_parent_type_to_later_blocks() -> None:
    """Unmatched lheading must not leave parentType='paragraph' for subsequent blocks."""
    observed: list[tuple[int, str]] = []

    def record_first(
        state: StateBlock, start_line: int, end_line: int, silent: bool
    ) -> bool:
        observed.append((start_line, state.parentType))
        return False

    md = MarkdownIt("commonmark")
    md.block.ruler.before("table", "record_first", record_first)
    md.parse("foo\n\nbar")

    assert observed == [(0, "root"), (2, "root")]
