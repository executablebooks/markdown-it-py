"""Tests for ``Ruler`` error handling with unknown rule names."""

from __future__ import annotations

from collections.abc import Callable

import pytest

from markdown_it.ruler import Ruler

RuleFn = Callable[[], bool]


def make_ruler() -> tuple[Ruler[RuleFn], RuleFn]:
    def existing() -> bool:
        return True

    ruler: Ruler[RuleFn] = Ruler()
    ruler.push("existing", existing)
    return ruler, existing


def test_at_unknown_rule_raises() -> None:
    ruler, existing = make_ruler()

    def replacement() -> bool:
        return False

    with pytest.raises(KeyError, match="Parser rule not found: missing"):
        ruler.at("missing", replacement)

    assert ruler.get_all_rules() == ["existing"]
    assert ruler.getRules() == [existing]


def test_before_unknown_rule_raises() -> None:
    ruler, existing = make_ruler()

    def new_rule() -> bool:
        return False

    with pytest.raises(KeyError, match="Parser rule not found: missing"):
        ruler.before("missing", "new", new_rule)

    assert ruler.get_all_rules() == ["existing"]
    assert ruler.getRules() == [existing]


def test_after_unknown_rule_raises() -> None:
    ruler, existing = make_ruler()

    def new_rule() -> bool:
        return False

    with pytest.raises(KeyError, match="Parser rule not found: missing"):
        ruler.after("missing", "new", new_rule)

    assert ruler.get_all_rules() == ["existing"]
    assert ruler.getRules() == [existing]
