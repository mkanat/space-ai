"""Collection traversal and Equal Contribution."""

from __future__ import annotations

from fractions import Fraction

from space.core.concepts import Collection, Entity, leaves, total_contributions


def test_leaves() -> None:
    """Visit each occurrence of an Entity, including those in shared subtrees."""
    a, b, c = Entity(), Entity(), Entity()
    ab = Collection(a, b)
    assert tuple(leaves(a)) == (a,)
    assert tuple(leaves(ab)) == (a, b)
    assert tuple(leaves(Collection(ab, Collection(c, ab)))) == (a, b, c, a, b)


def test_total_contributions() -> None:
    """Both descriptions of Carol's committees give her half the say (§30)."""
    a, b, c = Entity(), Entity(), Entity()
    assert total_contributions(c) == {c: Fraction(1)}
    expected = {a: Fraction(1, 4), b: Fraction(1, 4), c: Fraction(1, 2)}
    assert total_contributions(Collection(c, Collection(a, b))) == expected
    assert (
        total_contributions(Collection(Collection(c, a), Collection(c, b))) == expected
    )
