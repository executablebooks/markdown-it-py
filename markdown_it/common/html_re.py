"""Regexps to match html elements"""

import re

#: Whitespace as JavaScript's ``\s`` matches it in the upstream regexps.
#: Python's ``\s`` also matches U+001C-U+001F and U+0085, which are not
#: whitespace in CommonMark or JavaScript (see ``MD_TRIM_CHARS``).
whitespace = "[^\\S\\x1c-\\x1f\\x85]"

attr_name = "[a-zA-Z_:][a-zA-Z0-9:._-]*"

unquoted = "[^\"'=<>`\\x00-\\x20]+"
single_quoted = "'[^']*'"
double_quoted = '"[^"]*"'

attr_value = "(?:" + unquoted + "|" + single_quoted + "|" + double_quoted + ")"

# Whitespace allowed inside tags by spec (ASCII only, as in markdown-it 15.1.0:
# a Unicode `\s` overlaps `unquoted`, which made failed matches backtrack
# exponentially)
ws = "[ \\t\\n\\r]"

attribute = (
    "(?:" + ws + "+" + attr_name + "(?:" + ws + "*=" + ws + "*" + attr_value + ")?)"
)

open_tag = "<[A-Za-z][A-Za-z0-9\\-]*" + attribute + "*" + ws + "*\\/?>"

close_tag = "<\\/[A-Za-z][A-Za-z0-9\\-]*" + ws + "*>"
comment = "<!---?>|<!--[\\s\\S]*?-->"
processing = "<[?][\\s\\S]*?[?]>"
declaration = "<![A-Za-z][^>]*>"
cdata = "<!\\[CDATA\\[[\\s\\S]*?\\]\\]>"

HTML_TAG_RE = re.compile(
    # No leading `^`: applied via `.match(src, pos)`, which anchors at `pos`
    # without slicing `src[pos:]` (an O(len) copy per call, quadratic over a run).
    "(?:"
    + open_tag
    + "|"
    + close_tag
    + "|"
    + comment
    + "|"
    + processing
    + "|"
    + declaration
    + "|"
    + cdata
    + ")"
)
HTML_OPEN_CLOSE_TAG_STR = "^(?:" + open_tag + "|" + close_tag + ")"
HTML_OPEN_CLOSE_TAG_RE = re.compile(HTML_OPEN_CLOSE_TAG_STR)
