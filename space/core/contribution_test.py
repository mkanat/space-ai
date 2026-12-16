"""Exact shares at a common depth."""

from __future__ import annotations

from space.core import contribution
from space.core.concepts import Collection, Entity


def test_total_contributions() -> None:
    """Both descriptions of Carol's committees give her half the say (§30)."""
    a, b, c = Entity(), Entity(), Entity()
    first = Collection(c, Collection(a, b))
    second = Collection(Collection(c, a), Collection(c, b))
    units = contribution.units(c, first, second)
    assert units == 4
    assert contribution.totals(c, units) == {c: 4}
    expected = {a: 1, b: 1, c: 2}
    assert contribution.totals(first, units) == expected
    assert contribution.totals(second, units) == expected


def test_uneven_contributions() -> None:
    """Repeated shallow leaves and a deeply nested member share one scale."""
    a, b = Entity(), Entity()
    nested = Collection(a, b)
    for _ in range(69):
        nested = Collection(a, nested)
    units = contribution.units(a, nested)
    assert units == 2**70
    assert contribution.totals(nested, units) == {a: units - 1, b: 1}
