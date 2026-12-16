"""Collection traversal."""

from __future__ import annotations

from space.core import concepts
from space.core.concepts import Collection, Entity


def test_leaves() -> None:
    """Visit each occurrence of an Entity, including those in shared subtrees."""
    a, b, c = Entity(), Entity(), Entity()
    ab = Collection(a, b)
    assert tuple(concepts.leaves(a)) == (a,)
    assert tuple(concepts.leaves(ab)) == (a, b)
    assert tuple(concepts.leaves(Collection(ab, Collection(c, ab)))) == (a, b, c, a, b)
