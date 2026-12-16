"""The Observer operates on one universe at a time."""

from __future__ import annotations

from space.core.concepts import Similarity
from space.core.observer import Observer
from space.core.question import Question, SimilarityRelationship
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
    assert not right.decisions


def test_shared_symbol() -> None:
    """A decision about one Entity does not apply to another with the same symbol."""
    u = Universe()
    cat = Observer.create(u, "cat")
    dog = Observer.create(u, "dog")
    man = Observer.create(u, "man")
    other_cat = Observer.create(u, "cat")
    Observer.decide(u, Question(cat, dog, man).with_answer(Similarity.FIRST))
    assert cat.symbol == other_cat.symbol == "cat"
    assert u.forced(Question(cat, dog, man)) is Similarity.FIRST
    assert u.forced(Question(other_cat, dog, man)) is None


def test_collect() -> None:
    """Collecting retains the original members and leaves the universe unchanged."""
    u = Universe()
    a, b, c = (Observer.create(u) for _ in range(3))
    ab = Observer.collect(a, b)
    group = Observer.collect(c, ab)
    assert group.left is c
    assert group.right is ab
    assert u.entities == [a, b, c]
    assert not u.decisions
