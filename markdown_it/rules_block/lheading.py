# lheading (---, ==)
import logging

from ..common.utils import asciiTrim
from .state_block import StateBlock

LOGGER = logging.getLogger(__name__)


def getSetextMarker(state: StateBlock, line: int) -> str:
    """Return "=" or "-" for a setext heading underline, else ""."""
    if state.sCount[line] < state.blkIndent:
        return ""

    pos = state.bMarks[line] + state.tShift[line]
    maximum = state.eMarks[line]
    if pos >= maximum:
        return ""

    marker = state.src[pos]
    if marker not in ("-", "="):
        return ""

    pos = state.skipSpaces(state.skipCharsStr(pos, marker))
    return marker if pos >= maximum else ""


def lheading(state: StateBlock, startLine: int, endLine: int, silent: bool) -> bool:
    LOGGER.debug("entering lheading: %s, %s, %s, %s", state, startLine, endLine, silent)

    # A setext underline can interrupt a multi-line reference definition.
    if silent:
        # Same limit as in the loop below, also without the code rule.
        if state.sCount[startLine] - state.blkIndent > 3:
            return False
        return getSetextMarker(state, startLine) != ""

    level = None
    nextLine = startLine + 1
    ruler = state.md.block.ruler
    terminatorRules = ruler.getRules("paragraph")

    if state.is_code_block(startLine):
        return False

    oldParentType = state.parentType
    state.parentType = "paragraph"  # use paragraph to match terminatorRules

    # jump line-by-line until empty one or EOF
    while nextLine < endLine and not state.isEmpty(nextLine):
        # this would be a code block normally, but after paragraph
        # it's considered a lazy continuation regardless of what's there
        if state.sCount[nextLine] - state.blkIndent > 3:
            nextLine += 1
            continue

        # Check for underline in setext header
        marker = getSetextMarker(state, nextLine)
        if marker:
            level = 1 if marker == "=" else 2
            break

        # quirk for blockquotes, this line should already be checked by that rule
        if state.sCount[nextLine] < 0:
            nextLine += 1
            continue

        # Some tags can terminate paragraph without empty line.
        terminate = False
        for terminatorRule in terminatorRules:
            if terminatorRule(state, nextLine, endLine, True):
                terminate = True
                break
        if terminate:
            break

        nextLine += 1

    if not level:
        # Didn't find valid underline
        return False

    content = asciiTrim(state.getLines(startLine, nextLine, state.blkIndent, False))

    state.line = nextLine + 1

    token = state.push("heading_open", "h" + str(level), 1)
    token.markup = marker
    token.map = [startLine, state.line]

    token = state.push("inline", "", 0)
    token.content = content
    token.map = [startLine, state.line - 1]
    token.children = []

    token = state.push("heading_close", "h" + str(level), -1)
    token.markup = marker

    state.parentType = oldParentType

    return True
