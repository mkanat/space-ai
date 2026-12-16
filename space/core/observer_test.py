"""The Observer operates on one universe at a time."""

from __future__ import annotations

from space.core.concepts import Similarity, SimilarityRelationship
from space.core.observer import Observer
from space.core.universe import Universe


def test_separate_universes() -> None:
    """The same Observer can work with independent universes."""
    observer = Observer()
    left = Universe()
    right = Universe()
    a, b, c = (observer.create(left) for _ in range(3))
    d = observer.create(right)
    observer.decide(left, SimilarityRelationship(a, b, c, Similarity.EQUAL))
    assert left.entities == [a, b, c]
    assert right.entities == [d]
    assert not right.relationships


def test_collect() -> None:
    """Collecting retains the original members and leaves the universe unchanged."""
    u = Universe()
    a, b, c = (Observer.create(u) for _ in range(3))
    ab = Observer.collect(a, b)
    group = Observer.collect(c, ab)
    assert group.left is c
    assert group.right is ab
    assert u.entities == [a, b, c]
    assert not u.relationships
