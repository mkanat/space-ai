"""Check deductions as a consistent Universe grows."""

from __future__ import annotations

import pytest

from space.core.concepts import Question, Similarity
from space.core.observer import Observer
from space.core.universe import Universe

pytestmark = pytest.mark.usefixtures("audit_questions")


def test_retention() -> None:
    """An Entity deduction leaves the original Collection decision intact."""
    u = Universe()
    a, b, c = (Observer.create(u) for _ in range(3))
    q = Question(a, b, c)
    assert u.forced(q) is None
    question = Question(a, Observer.collect(a, b), Observer.collect(a, c))
    relationship = question.with_answer(Similarity.FIRST)
    Observer.decide(u, relationship)
    _ = Observer.create(u)
    assert u.forced(q) is Similarity.FIRST
    assert u.forced(Question(a, c, b)) is Similarity.SECOND
    assert u.decisions == [relationship]


def test_forced_answer_survives_consistent_additions() -> None:
    """A new Entity or an additional premise preserves an earlier deduction."""
    u = Universe()
    a, b, c, d = (Observer.create(u) for _ in range(4))
    Observer.decide(u, Question(a, b, c).with_answer(Similarity.FIRST))
    q = Question(a, c, b)
    assert u.forced(q) is Similarity.SECOND
    _ = Observer.create(u)
    assert u.forced(q) is Similarity.SECOND
    Observer.decide(u, Question(a, c, d).with_answer(Similarity.EQUAL))
    assert u.forced(q) is Similarity.SECOND
    assert len(u.decisions) == 2
