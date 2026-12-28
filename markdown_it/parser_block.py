"""Block-level tokenizer."""

from __future__ import annotations

from collections.abc import Callable
from copy import copy
import logging
from typing import TYPE_CHECKING

from . import rules_block
from .ruler import Ruler
from .rules_block.state_block import StateBlock
from .token import Token
from .utils import EnvType

if TYPE_CHECKING:
    from markdown_it import MarkdownIt

LOGGER = logging.getLogger(__name__)


RuleFuncBlockType = Callable[[StateBlock, int, int, bool], bool]
"""(state: StateBlock, startLine: int, endLine: int, silent: bool) -> matched: bool)

`silent` disables token generation, useful for lookahead.
"""

_rules: list[tuple[str, RuleFuncBlockType, list[str]]] = [
    # First 2 params - rule name & source. Secondary array - list of rules,
    # which can be terminated by this one.
    ("table", rules_block.table, ["paragraph", "reference"]),
    ("code", rules_block.code, []),
    ("fence", rules_block.fence, ["paragraph", "reference", "blockquote", "list"]),
    (
        "blockquote",
        rules_block.blockquote,
        ["paragraph", "reference", "blockquote", "list"],
    ),
    ("hr", rules_block.hr, ["paragraph", "reference", "blockquote", "list"]),
    ("list", rules_block.list_block, ["paragraph", "reference", "blockquote"]),
    ("reference", rules_block.reference, []),
    ("html_block", rules_block.html_block, ["paragraph", "reference", "blockquote"]),
    ("heading", rules_block.heading, ["paragraph", "reference", "blockquote"]),
    ("lheading", rules_block.lheading, []),
    ("paragraph", rules_block.paragraph, []),
]


def _buckets(
    rules: list[RuleFuncBlockType], *, lookahead: bool = False
) -> dict[str, list[RuleFuncBlockType]]:
    # Table depends on the next line. Setext and paragraph can change
    # parentType and call terminators even without a distinctive marker.
    common: tuple[RuleFuncBlockType, ...] = (
        rules_block.table,
        rules_block.lheading,
        rules_block.paragraph,
    )
    if lookahead:
        common += (rules_block.code,)

    buckets: dict[str, list[RuleFuncBlockType]] = {}
    for chars, possible in (
        (" ", ()),  # default for all other characters
        ("`~", (rules_block.fence,)),
        (">", (rules_block.blockquote,)),
        ("*-", (rules_block.hr, rules_block.list_block)),
        ("_", (rules_block.hr,)),
        ("+0123456789", (rules_block.list_block,)),
        ("[", (rules_block.reference,)),
        ("<", (rules_block.html_block,)),
        ("#", (rules_block.heading,)),
    ):
        allowed = {id(fn) for fn in common + possible}
        chain = [rule for rule in rules if id(rule) in allowed]
        for ch in chars:
            buckets[ch] = chain
    return buckets


def _terminator(
    buckets: dict[str, list[RuleFuncBlockType]],
) -> RuleFuncBlockType:
    default = buckets[" "]

    def terminate(state: StateBlock, line: int, end: int, silent: bool) -> bool:
        pos = state.bMarks[line] + state.tShift[line]
        marker = state.src[pos] if pos < state.eMarks[line] else " "
        for rule in buckets.get(marker, default):
            if rule(state, line, end, silent):
                return True
        return False

    return terminate


class _BlockRules(Ruler[RuleFuncBlockType]):
    """Private view for a parse with only built-in rules."""

    def __init__(self, ruler: Ruler[RuleFuncBlockType]) -> None:
        super().__init__()
        rules = ruler.getRules("")
        self.chains = {"": rules}
        self.buckets = _buckets(rules)
        for name in ("paragraph", "reference", "blockquote", "list"):
            chain = ruler.getRules(name)
            self.chains[name] = (
                [_terminator(_buckets(chain, lookahead=True))] if chain else []
            )

    def getRules(self, chainName: str = "") -> list[RuleFuncBlockType]:
        return self.chains[chainName]


class ParserBlock:
    """
    ParserBlock#ruler -> Ruler

    [[Ruler]] instance. Keep configuration of block rules.
    """

    def __init__(self) -> None:
        self.ruler = Ruler[RuleFuncBlockType]()
        self._compiled: tuple[list[RuleFuncBlockType], int, _BlockRules | None] | None
        self._compiled = None
        for name, rule, alt in _rules:
            self.ruler.push(name, rule, {"alt": alt})

    def tokenize(self, state: StateBlock, startLine: int, endLine: int) -> None:
        """Generate tokens for input range."""
        rules = self.ruler.getRules("")
        buckets = self.ruler.buckets if isinstance(self.ruler, _BlockRules) else None
        line = startLine
        maxNesting = state.md.options.maxNesting
        hasEmptyLines = False

        while line < endLine:
            if (
                buckets is None
                or state.bMarks[line] + state.tShift[line] >= state.eMarks[line]
            ):
                line = state.skipEmptyLines(line)
            state.line = line
            if line >= endLine:
                break
            if state.sCount[line] < state.blkIndent:
                # Termination condition for nested calls.
                # Nested calls currently used for blockquotes & lists
                break
            if state.level >= maxNesting:
                # If nesting level exceeded - skip tail to the end.
                # That's not ordinary situation and we should not care about content.
                state.line = endLine
                break

            # Try all possible rules.
            # On success, rule should:
            # - update `state.line`
            # - update `state.tokens`
            # - return True
            ok = False
            candidates = rules
            # Indentation is relative and tab-expanded. With code disabled
            # even a deeply indented line can start a fence or list.
            if buckets and state.sCount[line] - state.blkIndent < 4:
                marker = state.src[state.bMarks[line] + state.tShift[line]]
                candidates = buckets.get(marker, buckets[" "])
            for rule in candidates:
                ok = rule(state, line, endLine, False)
                if ok:
                    if state.line <= line:
                        raise RuntimeError("block rule didn't increment state.line")
                    break

            # this can only happen if user disables paragraph rule
            if not ok:
                raise RuntimeError("none of the block rules matched")

            # set state.tight if we had an empty line before current tag
            # i.e. latest empty line should not count
            state.tight = not hasEmptyLines

            line = state.line

            # paragraph might "eat" one newline after it in nested lists
            if (
                (buckets is None or not hasEmptyLines)
                and line - 1 < endLine
                and state.isEmpty(line - 1)
            ):
                hasEmptyLines = True

            if line < endLine and state.isEmpty(line):
                hasEmptyLines = True
                line += 1
                state.line = line

    def parse(
        self, src: str, md: MarkdownIt, env: EnvType, outTokens: list[Token]
    ) -> list[Token] | None:
        """Process input string and push block tokens into `outTokens`."""
        from .main import MarkdownIt

        if not src:
            return None

        state = StateBlock(src, md, env, outTokens)
        if (
            type(self) is not ParserBlock
            or type(md) is not MarkdownIt
            or md.block is not self
            or type(self.ruler) is not Ruler
        ):
            self.tokenize(state, state.line, state.lineMax)
            return state.tokens

        # Ruler invalidates its compiled lists on every configuration change.
        rules = self.ruler.getRules("")
        cached = self._compiled
        if cached is None or rules is not cached[0] or len(rules) != cached[1]:
            # A plugin may even change the current line and return False.
            # Never filter such chains or compare arbitrary callables by value.
            builtin = all(any(r is fn for _, fn, _ in _rules) for r in rules)
            compiled = _BlockRules(self.ruler) if builtin else None
            self._compiled = cached = (rules, len(rules), compiled)
        parser = self
        if cached[2] is not None:
            # Share the private lookahead chains with recursive calls, leaving
            # the public ruler and other parses untouched.
            state.md = copy(md)
            parser = state.md.block = copy(self)
            parser.ruler = cached[2]
        parser.tokenize(state, state.line, state.lineMax)
        return state.tokens
