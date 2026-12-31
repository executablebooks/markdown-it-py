from .state_core import StateCore

#: Characters of reference-expanded destinations and titles allowed in one
#: document, as in markdown-it 15.1.0 and cmark, unless the source is longer.
MIN_REFERENCE_BUDGET = 100000


def inline(state: StateCore) -> None:
    """Parse inlines"""
    # Repeated references to a long destination or title expand into quadratic
    # output, so the link and image rules spend from one budget for the whole
    # document.  Upstream leaves the remainder in ``env``; here it is dropped
    # again on the way out, so a parse adds no bookkeeping key of its own.
    budgeted = bool(state.env.get("references"))
    if budgeted:
        state.env["referenceBudget"] = max(MIN_REFERENCE_BUDGET, len(state.src))

    try:
        for token in state.tokens:
            if token.type == "inline":
                if token.children is None:
                    token.children = []
                state.md.inline.parse(
                    token.content, state.md, state.env, token.children
                )
    finally:
        if budgeted:
            state.env.pop("referenceBudget", None)
