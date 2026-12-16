"""Check deductions from comparisons of Entity distances."""

from __future__ import annotations

import pytest

from space.core.comparison_graph import ComparisonGraph
from space.core.concepts import Entity, Question, Similarity
from space.test_utils import verify

pytestmark = pytest.mark.usefixtures("audit_questions")


def test_cross_subject_chain() -> None:
    """Distance comparisons can propagate across subjects and through ties."""
    graph = ComparisonGraph()
    a, b, c, d, e = (Entity() for _ in range(5))
    # AB = BC < CD = DE < EA.
    graph.add(Question(b, a, c).with_answer(Similarity.EQUAL))
    graph.add(Question(c, b, d).with_answer(Similarity.FIRST))
    graph.add(Question(d, c, e).with_answer(Similarity.EQUAL))
    graph.add(Question(e, d, a).with_answer(Similarity.FIRST))
    assert graph.forced(Question(a, b, e)) is Similarity.FIRST
    assert graph.forced(Question(a, e, b)) is Similarity.SECOND
    assert graph.forced(Question(b, a, c)) is Similarity.EQUAL
    assert graph.forced(Question(a, c, d)) is None


@pytest.mark.parametrize("first", Similarity)
@pytest.mark.parametrize("second", Similarity)
def test_generated_triangles(first: Similarity, second: Similarity) -> None:
    """Every choice for two questions is realizable and leaves the right third choices."""
    graph = ComparisonGraph()
    a, b, c = Entity(), Entity(), Entity()
    remaining = Question(c, a, b)
    ab = Question(a, b, c).with_answer(first)
    bc = Question(b, c, a).with_answer(second)
    graph.add(ab)
    assert graph.forced(remaining) is None
    graph.add(bc)
    assert verify.feasible((ab, bc))
    forced = graph.forced(remaining)
    for choice in Similarity:
        trial = (ab, bc, remaining.with_answer(choice))
        assert verify.feasible(trial) == (forced is None or forced is choice)
