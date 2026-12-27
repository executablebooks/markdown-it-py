# HTML block
from __future__ import annotations

import logging
import re

from ..common.html_blocks import block_names
from ..common.html_re import HTML_OPEN_CLOSE_TAG_STR
from .state_block import StateBlock

LOGGER = logging.getLogger(__name__)

# What a start condition may be followed by: a space or a tab, as in CommonMark
# 0.31.2 and markdown-it 15.1.0.  Not `\s`, which in Python matches the Unicode
# spaces (U+00A0, U+2028, U+3000, ...) and U+0085 and U+001C to U+001F as well,
# none of which the tag grammar in `..common.html_re` accepts.
start_ws = "[ \\t]"

# An array of opening and corresponding closing sequences for html tags,
# last argument defines whether it can terminate a paragraph or not
HTML_SEQUENCES: list[tuple[re.Pattern[str], re.Pattern[str], bool]] = [
    (
        re.compile(
            "^<(?a:(script|pre|style|textarea))(?=(" + start_ws + "|>|$))",
            re.IGNORECASE,
        ),
        re.compile(r"<\/(?a:(script|pre|style|textarea))>", re.IGNORECASE),
        True,
    ),
    (re.compile(r"^<!--"), re.compile(r"-->"), True),
    (re.compile(r"^<\?"), re.compile(r"\?>"), True),
    (re.compile(r"^<![A-Za-z]"), re.compile(r">"), True),
    (re.compile(r"^<!\[CDATA\["), re.compile(r"\]\]>"), True),
    (
        re.compile(
            "^</?(?a:(" + "|".join(block_names) + "))(?=(" + start_ws + "|/?>|$))",
            re.IGNORECASE,
        ),
        re.compile(r"^$"),
        True,
    ),
    (re.compile(HTML_OPEN_CLOSE_TAG_STR + start_ws + "*$"), re.compile(r"^$"), False),
]


def html_block(state: StateBlock, startLine: int, endLine: int, silent: bool) -> bool:
    LOGGER.debug(
        "entering html_block: %s, %s, %s, %s", state, startLine, endLine, silent
    )
    pos = state.bMarks[startLine] + state.tShift[startLine]
    maximum = state.eMarks[startLine]

    if state.is_code_block(startLine):
        return False

    if not state.md.options.get("html", None):
        return False

    try:
        if state.src[pos] != "<":
            return False
    except IndexError:
        return False

    lineText = state.src[pos:maximum]

    html_seq = None
    for HTML_SEQUENCE in HTML_SEQUENCES:
        if HTML_SEQUENCE[0].search(lineText):
            html_seq = HTML_SEQUENCE
            break

    if not html_seq:
        return False

    if silent:
        # true if this sequence can be a terminator, false otherwise
        return html_seq[2]

    nextLine = startLine + 1

    # Block types 6 and 7 (the only ones whose end condition is a blank line)
    # have `^$` as their closing regexp. For all other types (1-5, e.g.
    # `<!--` comments), a blank line is regular content and must not terminate
    # the block - it ends only when its closing sequence is found.
    endsOnBlankLine = bool(html_seq[1].search(""))

    # If we are here - we detected HTML block.
    # Let's roll down till block end.
    if not html_seq[1].search(lineText):
        while nextLine < endLine:
            # An outdented blank line shouldn't end a block that doesn't end on a
            # blank line (e.g. a `<!--` comment inside a list item). Such blocks
            # must continue until their closing sequence regardless of indent.
            if state.sCount[nextLine] < state.blkIndent and (
                endsOnBlankLine or not state.isEmpty(nextLine)
            ):
                break

            pos = state.bMarks[nextLine] + state.tShift[nextLine]
            maximum = state.eMarks[nextLine]
            lineText = state.src[pos:maximum]

            if html_seq[1].search(lineText):
                if len(lineText) != 0:
                    nextLine += 1
                break
            nextLine += 1

    state.line = nextLine

    token = state.push("html_block", "", 0)
    token.map = [startLine, nextLine]
    token.content = state.getLines(startLine, nextLine, state.blkIndent, True)

    return True
