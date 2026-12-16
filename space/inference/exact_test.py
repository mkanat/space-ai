"""Check the complete deduction path against independent coordinate constraints."""

from __future__ import annotations

from unittest import mock

import pytest

from space.core.concepts import Similarity
from space.core.observer import Observer
from space.core.question import Question
from space.core.universe import Universe
from space.inference import exact
from space.test_utils import verify

pytestmark = pytest.mark.usefixtures("audit_questions")


def test_distance_order_shortcuts() -> None:
    """Pair orders suffice even when the distances have no shared endpoint."""
    u = Universe()
    a, b, c, d, e, f = (Observer.create(u) for _ in range(6))
    ac = Observer.collect(a, c)
    bc = Observer.collect(b, c)
    ad = Observer.collect(a, d)
    with mock.patch.object(exact, "infer_answer", side_effect=AssertionError):
        Observer.decide(u, Question(ac, bc, ad).with_answer(Similarity.FIRST))
        assert u.forced(Question(a, b, c)) is None
        assert u.forced(Question(Observer.collect(b, d), ad, bc)) is Similarity.FIRST
        assert (
            u.forced(Question(ac, Observer.collect(b, d), Observer.collect(e, f)))
            is None
        )
        # AB can shrink while all other lengths stay near one.
        assert u.forced(Question(a, b, ac)) is None


def test_half_distance_then_new_decision() -> None:
    """A new Collection decision can close an earlier open Entity question."""
    u = Universe()
    a, b, c = (Observer.create(u) for _ in range(3))
    m = Observer.collect(a, b)
    query = Question(a, c, b)
    assert u.forced(query) is None
    Observer.decide(u, Question(a, c, m).with_answer(Similarity.EQUAL))
    assert u.forced(query) is Similarity.FIRST
    with mock.patch.object(exact, "infer_answer", side_effect=AssertionError):
        assert u.forced(Question(a, b, c)) is Similarity.SECOND
    assert len(u.decisions) == 1


def test_inferred_tie_forces_member() -> None:
    """Agreement applies even when only transitivity supplies the Collection tie."""
    u = Universe()
    b, x, y, a = (Observer.create(u) for _ in range(4))
    m, z = Observer.collect(a, b), Observer.collect(a, x)
    Observer.decide(u, Question(a, y, x).with_answer(Similarity.FIRST))
    Observer.decide(u, Question(m, x, z).with_answer(Similarity.EQUAL))
    Observer.decide(u, Question(m, z, y).with_answer(Similarity.EQUAL))
    assert u.forced(Question(b, x, y)) is Similarity.FIRST
    assert len(u.decisions) == 3


def test_coincident_alternatives() -> None:
    """A distinct Entity and Collection can occupy the same mark (§33)."""
    u = Universe()
    a, b, c, other = (Observer.create(u) for _ in range(4))
    m = Observer.collect(a, b)
    Observer.decide(u, Question(c, a, b).with_answer(Similarity.EQUAL))
    q = Question(a, c, m)
    # C can be at the midpoint or off the line.
    assert u.forced(q) is None
    Observer.decide(u, q.with_answer(Similarity.EQUAL))
    assert u.forced(Question(other, c, m)) is Similarity.EQUAL


def test_nested_midpoint() -> None:
    """AC = BC forces AB/4 < AC, including degenerate triangles."""
    u = Universe()
    a, b, c = (Observer.create(u) for _ in range(3))
    n = Observer.collect(a, Observer.collect(a, b))
    Observer.decide(u, Question(c, a, b).with_answer(Similarity.EQUAL))
    assert u.forced(Question(a, n, c)) is Similarity.FIRST
    with mock.patch.object(exact, "infer_answer", side_effect=AssertionError):
        assert u.forced(Question(a, c, n)) is Similarity.SECOND
        # Caching the quarter-distance deduction adds no new constraint.
        assert u.forced(Question(a, b, c)) is None


def test_disconnected_decisions() -> None:
    """A separate midpoint decision leaves all three triangle answers possible."""
    u = Universe()
    a, b, c, x, y, z = (Observer.create(u) for _ in range(6))
    Observer.decide(
        u, Question(x, z, Observer.collect(x, y)).with_answer(Similarity.EQUAL)
    )
    assert u.forced(Question(a, b, c)) is None
    assert u.forced(Question(a, x, y)) is None
    assert u.forced(Question(x, a, y)) is None
    assert u.forced(Question(x, y, a)) is None
    assert u.forced(Question(x, z, y)) is Similarity.FIRST


def test_balanced_collections() -> None:
    """A preference by one group leaves another group's preference open."""
    u = Universe()
    a, b, c, d, x, y, z = (Observer.create(u) for _ in range(7))
    Observer.decide(
        u, Question(Observer.collect(a, b), x, y).with_answer(Similarity.FIRST)
    )
    assert u.forced(Question(Observer.collect(c, d), x, z)) is None


@pytest.mark.parametrize(
    ("entity_choice", "midpoint_choice"),
    [(None, None), *((s, None) for s in Similarity), *((None, s) for s in Similarity)],
)
def test_nested_answers(
    entity_choice: Similarity | None, midpoint_choice: Similarity | None
) -> None:
    """Check strict preferences, ties and genuine ambiguity with nested Collections."""
    u = Universe()
    a, b, c = (Observer.create(u) for _ in range(3))
    m = Observer.collect(a, b)
    if entity_choice is not None:
        Observer.decide(u, Question(c, a, b).with_answer(entity_choice))
    if midpoint_choice is not None:
        Observer.decide(u, Question(a, c, m).with_answer(midpoint_choice))
    for member in (a, b, c):
        n = Observer.collect(member, m)
        queries = [
            Question(a, n, c),
            Question(c, n, b),
            Question(n, a, c),
            Question(m, c, n),
            Question(c, m, n),
        ]
        if member is c:
            queries.append(Question(a, m, n))
        for q in queries:
            possible = [
                s
                for s in Similarity
                if verify.feasible([*u.decisions, q.with_answer(s)])
            ]
            assert possible
            assert u.forced(q) is (possible[0] if len(possible) == 1 else None)


def test_failure_is_not_ambiguity() -> None:
    """A failed inference must leave the question available to retry."""
    u = Universe()
    a, b, c = (Observer.create(u) for _ in range(3))
    Observer.decide(u, Question(c, a, b).with_answer(Similarity.EQUAL))
    q = Question(a, Observer.collect(a, Observer.collect(a, b)), c)
    with (
        mock.patch.object(exact, "infer_answer", side_effect=ArithmeticError),
        pytest.raises(ArithmeticError),
    ):
        _ = u.forced(q)
    assert u.forced(q) is Similarity.FIRST
