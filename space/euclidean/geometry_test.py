"""Check deductions as a consistent Universe grows."""

from __future__ import annotations

import itertools

import pytest

from space.core.concepts import Question, Similarity
from space.core.observer import Observer
from space.euclidean.geometry import ConflictError, Geometry
from space.test_utils import geometry as geometry_utils
from space.test_utils import verify

pytestmark = pytest.mark.usefixtures("audit_questions")


def test_retention() -> None:
    """A geometry view follows the universe. Deductions leave no entry."""
    u, a, b, c, _ = geometry_utils.four_entities()
    geometry = Geometry(u)
    q = Question(a, b, c)
    assert geometry.forced(q) is None
    relationship = q.with_answer(Similarity.FIRST)
    Observer.decide(u, relationship)
    _ = Observer.create(u)
    assert geometry.forced(q) is Similarity.FIRST
    assert geometry.forced(Question(a, c, b)) is Similarity.SECOND
    assert u.relationships == [relationship]


def test_forced_answer_survives_consistent_additions() -> None:
    """A new Entity or an additional premise preserves an earlier deduction."""
    u, a, b, c, d = geometry_utils.four_entities()
    geometry = Geometry(u)
    Observer.decide(u, Question(a, b, c).with_answer(Similarity.FIRST))
    q = Question(a, c, b)
    assert geometry.forced(q) is Similarity.SECOND
    _ = Observer.create(u)
    assert geometry.forced(q) is Similarity.SECOND
    Observer.decide(u, Question(a, c, d).with_answer(Similarity.EQUAL))
    assert geometry.forced(q) is Similarity.SECOND
    assert len(u.relationships) == 2


def test_cross_subject_chain() -> None:
    """Distance comparisons can propagate across subjects and through ties."""
    u, a, b, c, d = geometry_utils.four_entities()
    e = Observer.create(u)
    geometry = Geometry(u)
    # AB = BC < CD = DE < EA.
    Observer.decide(u, Question(b, a, c).with_answer(Similarity.EQUAL))
    Observer.decide(u, Question(c, b, d).with_answer(Similarity.FIRST))
    Observer.decide(u, Question(d, c, e).with_answer(Similarity.EQUAL))
    Observer.decide(u, Question(e, d, a).with_answer(Similarity.FIRST))
    assert geometry.forced(Question(a, b, e)) is Similarity.FIRST
    assert geometry.forced(Question(a, e, b)) is Similarity.SECOND
    assert geometry.forced(Question(b, a, c)) is Similarity.EQUAL
    assert geometry.forced(Question(a, c, d)) is None


def test_joint_conflict() -> None:
    """Any two sides of a strict cycle force the opposite answer on the third."""
    for i in range(3):
        u, a, b, c, _ = geometry_utils.four_entities()
        geometry = Geometry(u)
        questions = (Question(a, b, c), Question(b, c, a), Question(c, a, b))
        first, second = questions[:i] + questions[i + 1 :]
        geometry.decide(first, Similarity.FIRST)
        geometry.decide(second, Similarity.FIRST)
        q = questions[i]
        with pytest.raises(ConflictError):
            geometry.decide(q, Similarity.FIRST)
        assert geometry.forced(q) is Similarity.SECOND
        geometry.decide(q, Similarity.SECOND)
        assert u.relationships == [
            first.with_answer(Similarity.FIRST),
            second.with_answer(Similarity.FIRST),
        ]


def test_generated_triangles() -> None:
    """Every choice for two questions is realizable and leaves the right third choices."""
    for first, second in itertools.product(Similarity, repeat=2):
        u, a, b, c, _ = geometry_utils.four_entities()
        geometry = Geometry(u)
        geometry.decide(Question(a, b, c), first)
        geometry.decide(Question(b, c, a), second)
        assert len(u.relationships) == 2
        assert verify.feasible(u.relationships)
        remaining = Question(c, a, b)
        forced = geometry.forced(remaining)
        for choice in Similarity:
            trial = (*u.relationships, remaining.with_answer(choice))
            assert verify.feasible(trial) == (forced is None or forced is choice)
