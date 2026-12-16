"""Check deductions as a consistent Universe grows."""

from __future__ import annotations

import pytest

from space.core.concepts import Similarity
from space.core.observer import Observer
from space.core.question import Question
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


def test_committee() -> None:
    """An explicit committee tie lets each member break the tie in a larger group (§29)."""
    u = Universe()
    a, b, x, y = (Observer.create(u) for _ in range(4))
    committee = Observer.collect(a, b)
    Observer.decide(u, Question(a, x, y).with_answer(Similarity.FIRST))
    Observer.decide(u, Question(b, x, y).with_answer(Similarity.SECOND))
    Observer.decide(u, Question(committee, x, y).with_answer(Similarity.EQUAL))
    assert u.forced(Question(Observer.collect(a, committee), x, y)) is Similarity.FIRST
    assert u.forced(Question(Observer.collect(b, committee), x, y)) is Similarity.SECOND
    assert len(u.decisions) == 3


def test_reverse_agreement_extends_a_path() -> None:
    """A forced member answer connects distances without adding a decision."""
    u = Universe()
    a, b, x, y, z = (Observer.create(u) for _ in range(5))
    group = Observer.collect(a, b)
    Observer.decide(u, Question(group, x, y).with_answer(Similarity.EQUAL))
    Observer.decide(u, Question(b, y, z).with_answer(Similarity.FIRST))
    Observer.decide(u, Question(a, y, x).with_answer(Similarity.FIRST))
    # Agreement gives BX < BY, so BX < BZ before anyone asks about BX and BY.
    assert u.forced(Question(b, x, z)) is Similarity.FIRST
    assert u.forced(Question(b, x, y)) is Similarity.FIRST
    assert len(u.decisions) == 3
