"""Traversal preserves leaf order and multiplicity."""

from __future__ import annotations

from space.core.concepts import Collection, Entity, leaves


def test_leaves() -> None:
    """Visit each occurrence of an Entity, including those in shared subtrees."""
    a, b, c = Entity(), Entity(), Entity()
    ab = Collection(a, b)
    assert tuple(leaves(a)) == (a,)
    assert tuple(leaves(ab)) == (a, b)
    assert tuple(leaves(Collection(ab, Collection(c, ab)))) == (a, b, c, a, b)
