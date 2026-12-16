"""Check exact consequences of Equal Contribution."""

from __future__ import annotations

import pytest

from space.core.concepts import Collection, Similarity
from space.core.observer import Observer
from space.core.question import Question
from space.core.universe import Universe
from space.test_utils import geometry, verify

pytestmark = pytest.mark.usefixtures("audit_questions")


def test_collection_decision_after_matching() -> None:
    """A midpoint decision adds information beyond Entity orderings."""
    u = Universe()
    x, y, z = (Observer.create(u) for _ in range(3))
    Observer.decide(u, Question(z, x, y).with_answer(Similarity.EQUAL))
    midpoint = Observer.collect(x, y)
    q = Question(x, z, y)
    assert geometry.possible(u.decisions, q) == tuple(Similarity)
    Observer.decide(u, Question(x, z, midpoint).with_answer(Similarity.EQUAL))
    assert geometry.possible(u.decisions, q) == (Similarity.FIRST,)


def test_matching_after_new_decisions() -> None:
    """Crossed inequalities force a preference even when neither member can answer."""
    u = Universe()
    a, b, c, d, e = (Observer.create(u) for _ in range(5))
    subject = Observer.collect(a, b)
    inferred = Question(subject, c, d)
    # AC < CD < BD. The second chain BC < AB < AD completes the match.
    Observer.decide(u, Question(c, a, d).with_answer(Similarity.FIRST))
    Observer.decide(u, Question(d, c, b).with_answer(Similarity.FIRST))
    assert geometry.possible(u.decisions, inferred) == tuple(Similarity)
    Observer.decide(u, Question(b, c, a).with_answer(Similarity.FIRST))
    Observer.decide(u, Question(a, b, d).with_answer(Similarity.FIRST))
    assert u.forced(inferred) is Similarity.FIRST
    assert geometry.possible(u.decisions, inferred) == (Similarity.FIRST,)

    Observer.decide(u, Question(subject, d, e).with_answer(Similarity.FIRST))
    assert u.forced(Question(subject, c, e)) is Similarity.FIRST
    assert len(u.decisions) == 5


def test_midpoint_restricts_choice() -> None:
    """The perpendicular bisector excludes one answer before the midpoint is fixed."""
    u = Universe()
    x, y, z = (Observer.create(u) for _ in range(3))
    Observer.decide(u, Question(z, x, y).with_answer(Similarity.EQUAL))
    midpoint = Observer.collect(x, y)
    q = Question(x, z, midpoint)
    assert geometry.possible(u.decisions, q) == (Similarity.EQUAL, Similarity.SECOND)
    assert u.forced(q) is None
    assert geometry.possible(u.decisions, Question(x, midpoint, z)) == (
        Similarity.FIRST,
        Similarity.EQUAL,
    )
    assert len(u.decisions) == 1

    Observer.decide(u, q.with_answer(Similarity.EQUAL))
    # Z now coincides with the mark of (X,Y), but is a distinct participant.
    assert geometry.possible(u.decisions, Question(z, midpoint, y)) == (
        Similarity.FIRST,
    )
    assert geometry.possible(u.decisions, Question(x, y, z)) == (Similarity.SECOND,)
    other = Observer.create(u)
    tie = Question(other, z, midpoint)
    assert geometry.possible(u.decisions, tie) == (Similarity.EQUAL,)
    assert len(u.decisions) == 2


def test_midpoint_of_collections() -> None:
    """Equal contributions alone force a tie without any decisions."""
    u = Universe()
    a, b, c = (Observer.create(u) for _ in range(3))
    subject = Collection(Collection(a, b), c)
    assert geometry.possible(
        u.decisions, Question(subject, Collection(a, c), Collection(b, c))
    ) == (Similarity.EQUAL,)


@pytest.mark.parametrize("first", Similarity)
@pytest.mark.parametrize("second", Similarity)
def test_nested_questions(first: Similarity, second: Similarity) -> None:
    """Cross-check a nested Collection against independent coordinate constraints."""
    u = Universe()
    a, b, c = (Observer.create(u) for _ in range(3))
    Observer.decide(u, Question(a, b, c).with_answer(first))
    Observer.decide(u, Question(b, c, a).with_answer(second))
    q = Question(c, a, Collection(b, Collection(a, c)))
    choices = tuple(
        answer
        for answer in Similarity
        if verify.feasible([*u.decisions, q.with_answer(answer)])
    )
    assert geometry.possible(u.decisions, q) == choices
